"""
Agent orchestrator behind POST /api/v1/agent/explain.

    triage -> retrieve -> reason -> ground -> safety
                 ^           ^         |
                 |           +---------+  the verifier rejected something: the LLM revises
                 +---------------------+  the LLM asked for more guideline text

The two loops only exist in LLM mode and share one limit on calls and one on time. If the LLM is off,
fails, or yields nothing verifiable, the graph finishes in ``deterministic_template`` mode and says so
in ``warnings``.
"""

from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from src.agent.diagnostic_agent import (
    DISEASE_DISPLAY_NAMES,
    LLM_MODE,
    MAX_QUERY_CHARS,
    TEMPLATE_MODE,
    Analysis,
    Case,
    DiagnosticAgent,
    ReasonerOutput,
    select_hypotheses,
    template_claims,
)
from src.agent.evidence_grounder import EvidenceGrounder
from src.agent.evidence_rules import COUNTER, NEUTRAL, SUPPORTING, short_name
from src.agent.llm_client import LLMClient, LLMError, LLMOutputError
from src.agent.retriever import HybridGuidelineRetriever
from src.agent.safety_auditor import audit_red_flags
from src.agent.triage_rules import build_guideline_query
from src.data_pipeline.deidentifier import ClinicalDeidentifier

MAX_LLM_CALLS = 3
MIN_CALL_SECONDS = 2.0

TEMPLATE_INVESTIGATIONS = [
    "Đo chức năng thông khí phổi (Hô hấp ký) trước và sau nghiệm pháp giãn phế quản",
    "Chụp X-quang tim phổi thẳng hoặc CT lồng ngực liều thấp",
    "Xét nghiệm tổng phân tích tế bào máu và nồng độ CRP định lượng",
]


@dataclass
class DiagnosticGraphState:
    patient_id: str
    raw_clinical_notes: str
    requested_primary: Optional[str] = None
    requested_differential: Optional[str] = None
    calibrated_probabilities: Optional[Dict[str, float]] = None

    # triage
    clean_notes: str = ""
    primary_diagnosis: str = ""
    differential_diagnosis: str = ""
    guideline_query: str = ""

    # retrieve
    retrieved_guidelines: List[Dict[str, Any]] = field(default_factory=list)

    # reason / ground. Offsets in spans and audits always refer to clean_notes.
    reasoning_mode: str = TEMPLATE_MODE
    llm_model: Optional[str] = None
    llm_calls: int = 0
    differential_reasoning: str = ""
    grounded_spans: List[Dict[str, Any]] = field(default_factory=list)
    claim_audits: List[Dict[str, Any]] = field(default_factory=list)
    recommended_investigations: List[str] = field(default_factory=list)
    hallucination_filtered_count: int = 0

    # safety
    red_flags: List[str] = field(default_factory=list)

    warnings: List[str] = field(default_factory=list)
    trace: List[Dict[str, Any]] = field(default_factory=list)

    # LLM loop bookkeeping
    draft: Optional[ReasonerOutput] = None
    feedback: List[str] = field(default_factory=list)
    best: Optional[Analysis] = None
    llm_error: Optional[str] = None
    can_retry: bool = True
    followup_query: str = ""
    followup_done: bool = False
    deadline: float = 0.0
    last_call_s: float = 0.0


class DiagnosticStateGraph:
    def __init__(
        self,
        retriever: Optional[HybridGuidelineRetriever] = None,
        grounder: Optional[EvidenceGrounder] = None,
        deidentifier: Optional[ClinicalDeidentifier] = None,
        llm_client: Optional[LLMClient] = None,
        llm_budget_s: float = 90.0,
    ):
        self.retriever = retriever or HybridGuidelineRetriever()
        self.grounder = grounder or EvidenceGrounder(fuzzy_threshold=0.88)
        self.deidentifier = deidentifier or ClinicalDeidentifier(spacy_model=None, use_ner=False)
        self.agent = DiagnosticAgent(llm_client, self.grounder) if llm_client else None
        self.llm_budget_s = llm_budget_s
        self._nodes: Dict[str, Callable[[DiagnosticGraphState], str]] = {
            "triage": self._triage,
            "retrieve": self._retrieve,
            "reason": self._reason,
            "ground": self._ground,
            "safety": self._safety,
        }

    def invoke(self, state: DiagnosticGraphState) -> DiagnosticGraphState:
        node: Optional[str] = "triage"
        while node is not None:
            started = time.perf_counter()
            detail = self._nodes[node](state)
            elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
            state.trace.append({"node": node, "detail": detail, "duration_ms": elapsed_ms})
            node = self._next(node, state)
        return state

    def _next(self, node: str, state: DiagnosticGraphState) -> Optional[str]:
        if node != "ground":
            return {"triage": "retrieve", "retrieve": "reason", "reason": "ground"}.get(node)
        if state.reasoning_mode == TEMPLATE_MODE:
            return "safety"

        may_call_again = (
            state.can_retry
            and state.llm_calls < MAX_LLM_CALLS
            # A call that cannot finish in time would only delay the answer.
            and state.deadline - time.monotonic() > max(state.last_call_s, MIN_CALL_SECONDS)
        )
        if may_call_again and state.followup_query and not state.followup_done:
            return "retrieve"
        if may_call_again and state.feedback:
            return "reason"
        if state.best is not None and state.best.spans:
            return "safety"
        if state.best is not None and state.best.is_undecided:
            state.warnings.append(
                "Theo LLM, bệnh án không có dữ kiện nào giúp phân biệt "
                f"{state.primary_diagnosis} với {state.differential_diagnosis}."
            )
            return "safety"

        reason = state.llm_error or "không có trích dẫn nào của LLM khớp với bệnh án"
        state.warnings.append(f"Chế độ LLM không dùng được ({reason}); đã chuyển sang {TEMPLATE_MODE}.")
        state.reasoning_mode = TEMPLATE_MODE
        state.best = None
        return "reason"

    # ----------------------------------------------------------------- nodes (return a trace line)

    def _triage(self, state: DiagnosticGraphState) -> str:
        state.clean_notes = self.deidentifier.deidentify_text(state.raw_clinical_notes)
        state.primary_diagnosis, state.differential_diagnosis = select_hypotheses(
            state.clean_notes,
            state.calibrated_probabilities,
            state.requested_primary,
            state.requested_differential,
        )
        state.guideline_query = build_guideline_query(
            state.primary_diagnosis, state.differential_diagnosis
        )
        # An unknown label has no guideline to argue from, so the LLM is not asked about it.
        if self.agent is not None and state.primary_diagnosis in DISEASE_DISPLAY_NAMES:
            state.reasoning_mode = LLM_MODE
            state.llm_model = self.agent.llm_client.model
            state.deadline = time.monotonic() + self.llm_budget_s
        return f"Khử định danh; H1={state.primary_diagnosis}, H2={state.differential_diagnosis}"

    def _retrieve(self, state: DiagnosticGraphState) -> str:
        query = state.guideline_query
        if state.followup_query:
            query, state.followup_done = state.followup_query, True
        known = {g["chunk_id"] for g in state.retrieved_guidelines}
        found = [g for g in self.retriever.retrieve(query=query, top_k=3) if g["chunk_id"] not in known]
        state.retrieved_guidelines += found
        if state.followup_done:
            state.feedback.append(
                f"Đã tra thêm phác đồ theo yêu cầu, có {len(found)} đoạn mới trong PHÁC ĐỒ."
            )
            return f"LLM yêu cầu tra thêm “{query}”: {len(found)} đoạn mới"
        return f"{len(found)} đoạn phác đồ"

    def _reason(self, state: DiagnosticGraphState) -> str:
        if state.reasoning_mode == TEMPLATE_MODE:
            return "Xếp câu lâm sàng theo luật cố định"
        previous, state.draft = state.draft, None
        state.llm_calls += 1
        state.llm_error = None
        started = time.monotonic()
        try:
            state.draft = self.agent.draft(
                self._case(state),
                timeout_s=max(state.deadline - time.monotonic(), MIN_CALL_SECONDS),
                previous=previous,
                feedback=state.feedback,
            )
        except LLMOutputError as exc:
            state.llm_error = str(exc)
            state.feedback = [f"{exc}. Chỉ trả về một đối tượng JSON ngắn gọn đúng khuôn mẫu."]
            return f"LLM lần {state.llm_calls}: {exc}"
        except LLMError as exc:
            state.llm_error = str(exc)
            state.can_retry = False
            return f"LLM lần {state.llm_calls}: {exc}"
        finally:
            state.last_call_s = time.monotonic() - started
        return f"LLM lần {state.llm_calls} trả về bản nháp"

    def _ground(self, state: DiagnosticGraphState) -> str:
        if state.reasoning_mode == TEMPLATE_MODE:
            return self._ground_template(state)
        if state.draft is None:
            return "Không có bản nháp để kiểm chứng"
        analysis = self.agent.verify(self._case(state), state.draft)
        state.feedback = list(analysis.issues)
        if not analysis.spans and not analysis.is_undecided:
            state.feedback.append("Chưa có trích dẫn hợp lệ nào; hãy chép nguyên văn từ BỆNH ÁN.")
        if not state.followup_done:
            state.followup_query = state.draft.guideline_query.strip()[:MAX_QUERY_CHARS]
        # A revision replaces the earlier draft only if it verifies at least as well. One that fixed
        # nothing ends the loop: at temperature 0 another round only costs the user time.
        if state.best is not None and analysis.quality <= state.best.quality:
            state.can_retry = False
        if state.best is None or analysis.quality >= state.best.quality:
            state.best = analysis
        return (
            f"{len(analysis.spans)} trích dẫn khớp bệnh án, {analysis.rejected_count} bị loại, "
            f"{len(state.feedback)} lỗi cần sửa"
        )

    def _ground_template(self, state: DiagnosticGraphState) -> str:
        claims = template_claims(
            state.clean_notes, state.primary_diagnosis, state.differential_diagnosis
        )
        state.grounded_spans, state.hallucination_filtered_count = self.grounder.ground_evidence_claims(
            raw_clinical_note=state.clean_notes, claims=claims
        )
        state.claim_audits = self.grounder.ground_claims_detailed(
            state.clean_notes, [c["text"] for c in claims]
        )
        for audit, claim in zip(state.claim_audits, claims):
            audit["category"] = claim["category"]
        counts = Counter(span["category"] for span in state.grounded_spans)
        state.recommended_investigations = list(TEMPLATE_INVESTIGATIONS)
        state.differential_reasoning = (
            f"Giả thuyết cần đối chiếu (chế độ {TEMPLATE_MODE}): "
            f"{state.primary_diagnosis} và {state.differential_diagnosis}. "
            f"Theo luật cố định, {counts[SUPPORTING]} câu gợi ý {short_name(state.primary_diagnosis)}, "
            f"{counts[COUNTER]} câu gợi ý {short_name(state.differential_diagnosis)}, "
            f"{counts[NEUTRAL]} câu chưa phân loại. Số câu không nói lên bệnh nào khả năng cao hơn. "
            "Các trích đoạn phác đồ cần được bác sĩ kiểm tra nguồn và phiên bản trước khi quyết định."
        )
        return f"{len(state.grounded_spans)} câu khớp bệnh án"

    def _safety(self, state: DiagnosticGraphState) -> str:
        state.red_flags = audit_red_flags(state.clean_notes)
        rule_count = len(state.red_flags)
        if state.best is not None:
            best = state.best
            state.grounded_spans = best.spans
            state.claim_audits = best.audits
            state.hallucination_filtered_count = best.rejected_count
            state.recommended_investigations = best.investigations
            state.red_flags += best.red_flags
            state.differential_reasoning = best.reasoning or (
                "Phần biện luận của LLM đã bị lược bỏ vì trống hoặc mâu thuẫn với bệnh án. "
                "Xem các trích dẫn đã kiểm chứng bên dưới."
            )
        return f"{rule_count} cờ đỏ theo luật, {len(state.red_flags) - rule_count} do LLM gợi ý"

    @staticmethod
    def _case(state: DiagnosticGraphState) -> Case:
        return Case(
            note=state.clean_notes,
            h1=state.primary_diagnosis,
            h2=state.differential_diagnosis,
            probabilities={k.upper(): float(v) for k, v in (state.calibrated_probabilities or {}).items()},
            guidelines=state.retrieved_guidelines,
        )

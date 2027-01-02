"""
Agent Consultation & Clinical Explainability Router
M-CDSS Phase 2 / Backlog 05 (Task 3.4 & Task 2.3)

HTTP layer over DiagnosticStateGraph: differential reasoning (deterministic template, or an LLM when
MCDSS_LLM_BASE_URL is set), guideline retrieval and character-offset evidence grounding.
"""

import threading
import time
from functools import lru_cache
from fastapi import APIRouter, HTTPException

from src.agent.diagnostic_agent import DISEASE_DISPLAY_NAMES
from src.agent.diagnostic_graph import DiagnosticGraphState, DiagnosticStateGraph
from src.agent.evidence_grounder import EvidenceGrounder
from src.agent.llm_client import LLMError, llm_time_budget_s, load_llm_client
from src.agent.retriever import HybridGuidelineRetriever, build_default_retriever
from src.api.schemas import (
    AgentExplainRequest,
    AgentExplainResponse,
    AgentStep,
    ClaimAudit,
    EvidenceSpan,
    GuidelineReference,
)
from src.data_pipeline.deidentifier import ClinicalDeidentifier

router = APIRouter(prefix="/agent")

grounder = EvidenceGrounder(fuzzy_threshold=0.88)
deidentifier = ClinicalDeidentifier(spacy_model=None, use_ner=False)

_retriever_lock = threading.Lock()


@lru_cache(maxsize=1)
def _build_retriever() -> HybridGuidelineRetriever:
    return build_default_retriever()


def get_retriever() -> HybridGuidelineRetriever:
    """Built on first use (or by the startup warm-up thread), never twice concurrently."""
    with _retriever_lock:
        return _build_retriever()


@router.options("/explain")
def options_explain():
    """Direct OPTIONS handler for CORS preflight."""
    return {"status": "ok"}


@router.post("/explain", response_model=AgentExplainResponse)
def explain_clinical_case(request: AgentExplainRequest) -> AgentExplainResponse:
    """
    Compare the two leading hypotheses against the note and the clinical guidelines.

    Every returned span is verified against the de-identified note (`display_note`). This proves where
    the text comes from, not that its clinical interpretation is right.
    """
    start_time = time.time()
    if len(request.clinical_notes.strip()) < 5:
        raise HTTPException(
            status_code=422,
            detail="Bệnh án lâm sàng quá ngắn, vui lòng nhập ít nhất 5 ký tự để phân tích.",
        )

    warnings = []
    try:
        llm_client = load_llm_client()
    except LLMError as exc:
        llm_client = None
        warnings.append(f"Chế độ LLM bị tắt do cấu hình: {exc}.")

    retriever = get_retriever()
    state = DiagnosticStateGraph(
        retriever=retriever,
        grounder=grounder,
        deidentifier=deidentifier,
        llm_client=llm_client,
        llm_budget_s=llm_time_budget_s(),
    ).invoke(
        DiagnosticGraphState(
            patient_id=request.patient_id or "PT-001",
            raw_clinical_notes=request.clinical_notes,
            requested_primary=request.target_diagnosis,
            requested_differential=request.differential_diagnosis,
            calibrated_probabilities=request.calibrated_probabilities,
        )
    )

    top1, top2 = state.primary_diagnosis, state.differential_diagnosis
    if (
        request.calibrated_probabilities
        and request.target_diagnosis
        and request.target_diagnosis.upper() != top1
    ):
        warnings.append(
            f"Client target_diagnosis '{request.target_diagnosis}' was disregarded as ground truth "
            f"in favor of calibrated model probabilities (top prediction: {top1})."
        )
    warnings += state.warnings

    guideline_refs = [
        GuidelineReference(
            chunk_id=c["chunk_id"],
            source_id=c.get("source_id", ""),
            version=c.get("version", ""),
            section_locator=c.get("section_locator", ""),
            source_verified=c.get("source_verified", False),
            guideline_source=c["guideline_source"],
            disease_entity=c["disease_entity"],
            section_title=c["section_title"],
            clinical_category=c["clinical_category"],
            evidence_level=c.get("evidence_level") or "N/A",
            text_content=c["text_content"],
            relevance_score=c.get("relevance_score", 1.0),
        )
        for c in state.retrieved_guidelines
    ]
    grounded_spans = [
        EvidenceSpan(
            start_char=s["start_char"],
            end_char=s["end_char"],
            text=s["text"],
            category=s["category"],
            label=s["label"],
            reason=s.get("reason"),
            confidence=s.get("confidence", 1.0),
            is_exact=s.get("is_exact", True),
        )
        for s in state.grounded_spans
    ]
    # Unclassified sentences are shown for context; they are not evidence for either hypothesis.
    has_insufficient_evidence = top1 not in DISEASE_DISPLAY_NAMES or all(
        span.category == "neutral" for span in grounded_spans
    )

    return AgentExplainResponse(
        status="insufficient_evidence" if has_insufficient_evidence else "success",
        reasoning_mode=state.reasoning_mode,
        llm_model=state.llm_model if state.reasoning_mode == "llm" else None,
        agent_trace=[AgentStep(**step) for step in state.trace],
        retrieval_mode=retriever.last_retrieval_metadata.get("mode"),
        embedding_mode=retriever.embedding_mode,
        patient_id=state.patient_id,
        display_note=state.clean_notes,
        primary_diagnosis=top1,
        primary_diagnosis_name=DISEASE_DISPLAY_NAMES.get(top1, top1),
        differential_diagnosis=top2,
        differential_diagnosis_name=DISEASE_DISPLAY_NAMES.get(top2, top2),
        top1_diagnosis=top1,
        top2_diagnosis=top2,
        differential_reasoning=state.differential_reasoning,
        grounded_spans=grounded_spans,
        verified_spans=grounded_spans,
        guideline_references=guideline_refs,
        guideline_citations=guideline_refs,
        claim_audits=[ClaimAudit(**item) for item in state.claim_audits],
        red_flags=state.red_flags,
        recommended_investigations=state.recommended_investigations if guideline_refs else [],
        hallucination_filtered_count=state.hallucination_filtered_count,
        has_insufficient_evidence=has_insufficient_evidence,
        warning=" ".join(warnings) or None,
        execution_time_ms=round((time.time() - start_time) * 1000, 2),
    )

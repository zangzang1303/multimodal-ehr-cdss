"""LLM mode of /agent/explain: client, verification of LLM output, self-correction loop, fallback."""

import copy
import json

import httpx
import pytest

from src.agent.diagnostic_agent import (
    SYSTEM_PROMPT,
    Case,
    DiagnosticAgent,
    ReasonerOutput,
    response_schema,
    select_hypotheses,
)
from src.agent.diagnostic_graph import MAX_LLM_CALLS, DiagnosticGraphState, DiagnosticStateGraph
from src.agent.llm_client import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    LLMError,
    LLMOutputError,
    OpenAICompatibleClient,
    is_local_endpoint,
    load_llm_client,
    parse_json_object,
)
from src.agent.retriever import HybridGuidelineRetriever
from src.agent.safety_auditor import audit_red_flags, is_negated

NOTE = (
    "Patient ID: PT-9 | Name: Nguyễn Văn An\n"
    "Bệnh nhân nam 65 tuổi, khó thở tiến triển dai dẳng khi gắng sức.\n"
    "Tiền sử hút thuốc lá 35 bao-năm.\n"
    "FEV1/FVC = 0.58 sau thuốc giãn phế quản.\n"
    "Không có dấu hiệu phù chân hay khó thở kịch phát về đêm.\n"
    "SpO2: 85% khí trời."
)
GUIDELINE = {
    "chunk_id": "GOLD_2024_DIAG_01",
    "source_id": "GOLD_2024",
    "version": "2024",
    "section_title": "Chẩn đoán COPD",
    "section_locator": "Trang 14",
    "text_content": "Tiêu chuẩn vàng: FEV1/FVC < 0.70 sau giãn phế quản.",
}
GOOD = {
    "evidence": [
        {
            "quote": "Tiền sử hút thuốc lá 35 bao-năm",
            "interpretation": "Yếu tố nguy cơ chính của COPD.",
            "guideline_chunk_id": None,
            "supports": "COPD",
        }
    ],
    "red_flags": [{"quote": "SpO2: 85% khí trời", "concern": "Giảm oxy máu nặng"}],
    "recommended_investigations": [],
    "differential_reasoning": "Hút thuốc 35 bao-năm và FEV1/FVC 0.58 nghiêng về COPD.",
    "guideline_query": "",
}


def reply(**changes):
    return {**copy.deepcopy(GOOD), **changes}


def claim(quote, supports="COPD", **extra):
    return {"quote": quote, "supports": supports, **extra}


class FakeLLM:
    """Replays scripted answers; an exception in the script is raised."""

    model = "fake-llm"

    def __init__(self, *script):
        self.script = list(script)
        self.calls = []

    def generate_json(self, messages, schema, timeout_s):
        self.calls.append(messages)
        answer = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if isinstance(answer, Exception):
            raise answer
        return answer


def run_graph(llm, note=NOTE, **state):
    state = {"requested_primary": "COPD", "requested_differential": "ASTHMA", **state}
    graph = DiagnosticStateGraph(retriever=HybridGuidelineRetriever(), llm_client=llm)
    return graph.invoke(DiagnosticGraphState(patient_id="PT-9", raw_clinical_notes=note, **state))


def verify(output):
    case = Case(NOTE, "COPD", "ASTHMA", {"COPD": 0.823, "ASTHMA": 0.12}, [GUIDELINE])
    return DiagnosticAgent(FakeLLM(output)).verify(case, ReasonerOutput.model_validate(output))


# ------------------------------------------------------------------ verification


def test_verified_claims_keep_exact_offsets_and_citation():
    result = verify(
        reply(
            evidence=[
                claim("FEV1/FVC = 0.58", interpretation="Dưới ngưỡng 0.70", guideline_chunk_id="[GOLD_2024_DIAG_01]")
            ],
            recommended_investigations=[{"test": "Đo hô hấp ký", "guideline_chunk_id": "GOLD_2024_DIAG_01"}],
        )
    )
    assert result.issues == []
    for span in result.spans:
        assert NOTE[span["start_char"] : span["end_char"]] == span["text"]
    supporting = next(s for s in result.spans if s["category"] == "supporting")
    assert supporting["reason"] == "Dưới ngưỡng 0.70 [GOLD_2024_DIAG_01]"
    assert result.investigations == ["Đo hô hấp ký [GOLD_2024_DIAG_01]"]
    assert "“SpO2: 85% khí trời”" in result.red_flags[0]


@pytest.mark.parametrize(
    "quote, problem",
    [
        ("Troponin tăng gấp 20 lần", "không có nguyên văn"),
        ("Patient ID: PT-9 | Name", "dòng hành chính"),
        ("khó thở kịch phát về đêm", "phủ định"),
        # Seen with a real 4B model: the whole note returned as one quote.
        (NOTE[NOTE.index("Bệnh nhân nam") :], "gộp nhiều câu"),
    ],
)
def test_bad_quotes_are_rejected_and_reported(quote, problem):
    result = verify(reply(evidence=[claim(quote)], red_flags=[]))
    assert result.spans == []
    assert result.rejected_count == 1
    assert problem in result.issues[0]
    assert result.audits[0]["status"] == "unverified"


def test_full_negated_sentence_is_accepted():
    quote = "Không có dấu hiệu phù chân hay khó thở kịch phát về đêm"
    assert len(verify(reply(evidence=[claim(quote)], red_flags=[])).spans) == 1


def test_same_quote_for_both_hypotheses_is_rejected():
    quote = "Tiền sử hút thuốc lá 35 bao-năm"
    result = verify(reply(evidence=[claim(quote), claim(quote, "ASTHMA")], red_flags=[]))
    assert result.spans == [] and result.rejected_count == 2


def test_evidence_is_filed_under_the_disease_it_supports():
    evidence = [
        claim("Tiền sử hút thuốc lá 35 bao-năm"),
        claim("khó thở tiến triển dai dẳng khi gắng sức", "ASTHMA"),
        claim("FEV1/FVC = 0.58 sau thuốc giãn phế quản", "NEITHER"),
        claim("SpO2: 85% khí trời", "LUPUS"),
    ]
    result = verify(reply(evidence=evidence, red_flags=[]))
    assert [s["category"] for s in result.spans] == ["counter", "supporting"]  # in note order
    assert len(result.issues) == 1 and "LUPUS" in result.issues[0]


def test_invented_numbers_and_citations_are_removed():
    result = verify(
        reply(
            evidence=[
                claim("Tiền sử hút thuốc lá 35 bao-năm", interpretation="BNP 1500 pg/mL", guideline_chunk_id="FAKE_01")
            ],
            recommended_investigations=[{"test": "CT ngực", "guideline_chunk_id": "FAKE_02"}],
            differential_reasoning="Bệnh nhân hút thuốc 50 bao-năm, xác suất 82%.",
        )
    )
    assert next(s for s in result.spans if s["category"] == "supporting")["reason"] is None
    assert result.investigations == []
    assert result.reasoning == ""
    text = " ".join(result.issues)
    assert "1500" in text and "FAKE_01" in text and "FAKE_02" in text and "50" in text
    assert "82" not in text  # the model probability is a legitimate number


@pytest.mark.parametrize(
    "prose, problem",
    [
        ("Phù chân gợi ý suy tim.", "phù (bệnh án ghi là không có)"),
        ("Bệnh nhân có dị ứng nên nghiêng về hen.", "dị ứng (bệnh án không nhắc tới)"),
        ("Không phù chân nên ít nghĩ suy tim.", None),
        ("Thiếu thông tin về dị ứng.", None),
        ("Thiếu phù và khó thở kịch phát về đêm, ít nghĩ suy tim.", None),
        ("Thiếu máu, phù chân gợi ý suy tim.", "phù (bệnh án ghi là không có)"),
        ("Không đạt tiêu chuẩn COPD (cần < ", "bị cụt"),
        ("Loại trừ viêm phổi (PNEUMON", "bị cụt"),
        ("Hút thuốc lá nhiều năm phù hợp với COPD.", None),
    ],
)
def test_prose_contradicting_the_note_is_removed(prose, problem):
    result = verify(reply(differential_reasoning=prose))
    if problem:
        assert result.reasoning == "" and problem in result.issues[0]
    else:
        assert result.reasoning == prose and result.issues == []


def test_prose_copied_from_the_prompt_example_is_removed():
    # Seen with a real 0.6B model: the example's conclusion came back as the patient's.
    start = SYSTEM_PROMPT.index("Khởi phát đột ngột ở ngón chân cái")
    leaked = SYSTEM_PROMPT[start : SYSTEM_PROMPT.index('"', start)]
    result = verify(reply(differential_reasoning=leaked))
    assert result.reasoning == "" and "ví dụ mẫu" in result.issues[0]


@pytest.mark.parametrize(
    "reading, contradiction",
    [
        # Wrong sides seen with a real 4B model: the explanation was right, the side was not.
        ("Không có dấu hiệu hen, làm giảm khả năng H2.", True),
        ("Thiếu cơn kịch phát, loại trừ hen phế quản.", True),
        ("Kết quả bình thường nên hen phế quản ít khả thi.", True),
        ("Reduces the likelihood of asthma.", True),
        ("Phù hợp với hen, làm giảm khả năng COPD.", False),
        ("Gợi ý hen phế quản, không phù hợp với COPD.", False),
        ("Không phù hợp với hen, cũng không phù hợp với COPD.", False),
        ("Triệu chứng điển hình của hen phế quản.", False),
    ],
)
def test_explanation_must_agree_with_the_chosen_side(reading, contradiction):
    evidence = [claim("Tiền sử hút thuốc lá 35 bao-năm", "ASTHMA", interpretation=reading)]
    result = verify(reply(evidence=evidence, red_flags=[]))
    assert (result.rejected_count == 1) is contradiction
    assert any("supports lại là ASTHMA" in issue for issue in result.issues) is contradiction


def test_red_flag_does_not_hide_the_same_sentence_as_evidence():
    quote = "SpO2: 85% khí trời"
    result = verify(reply(evidence=[claim(quote)], red_flags=[claim(quote, concern="Suy hô hấp")]))
    assert [s["category"] for s in result.spans] == ["supporting"]
    assert quote in result.red_flags[0]


def test_red_flag_without_a_stated_danger_is_dropped():
    result = verify(reply(red_flags=[claim("SpO2: 85% khí trời", concern=" ")]))
    assert result.red_flags == [] and result.issues == []


def test_stray_json_delimiter_is_trimmed_from_prose():
    result = verify(reply(differential_reasoning="Nghiêng về COPD.”, "))
    assert result.reasoning == "Nghiêng về COPD."


def test_llm_keys_are_declared_in_alphabetical_order():
    """Ollama writes keys alphabetically, other servers as declared; both must give the same order."""
    schema = response_schema("COPD", "ASTHMA", ["GOLD_2024_DIAG_01"])
    for definition in [schema, *schema["$defs"].values()]:
        keys = list(definition["properties"])
        assert keys == sorted(keys) == definition["required"]
    assert list(schema["properties"]).index("evidence") < list(schema["properties"]).index("reasoning")
    assert list(schema["$defs"]["EvidenceItem"]["properties"]) == ["quote", "reading", "source_id", "supports"]


def test_schema_fixes_the_codes_and_prompt_example_matches_it():
    schema = response_schema("COPD", "ASTHMA", ["GOLD_2024_DIAG_01"])
    supports = schema["$defs"]["EvidenceItem"]["properties"]["supports"]
    assert supports["enum"] == ["COPD", "ASTHMA", "NEITHER"]
    for name in ("EvidenceItem", "InvestigationItem"):
        assert schema["$defs"][name]["properties"]["source_id"]["enum"] == ["", "GOLD_2024_DIAG_01"]
    example = json.loads(SYSTEM_PROMPT[SYSTEM_PROMPT.index('{"evidence"') :])
    assert list(example) == list(schema["properties"])
    assert ReasonerOutput.model_validate(example).model_dump(by_alias=True) == example


# ------------------------------------------------------------------ graph


def nodes(state):
    return [step["node"] for step in state.trace]


def test_llm_mode_happy_path_uses_one_call():
    llm = FakeLLM(reply())
    state = run_graph(llm)
    assert state.reasoning_mode == "llm" and state.llm_model == "fake-llm"
    assert nodes(state) == ["triage", "retrieve", "reason", "ground", "safety"]
    assert state.differential_reasoning == GOOD["differential_reasoning"]
    assert state.warnings == []


def test_llm_only_sees_the_deidentified_note():
    llm = FakeLLM(reply())
    run_graph(llm)
    sent = json.dumps(llm.calls, ensure_ascii=False)
    assert "Nguyễn Văn An" not in sent and "[REDACTED_NAME]" in sent


def test_self_correction_replaces_hallucinated_quote():
    llm = FakeLLM(reply(evidence=[claim("Troponin tăng gấp 20 lần")]), reply())
    state = run_graph(llm)
    assert len(llm.calls) == 2
    assert "Troponin tăng gấp 20 lần" in llm.calls[1][-1]["content"]
    assert state.hallucination_filtered_count == 0
    assert any("35 bao-năm" in s["text"] for s in state.grounded_spans)


def test_worse_revision_does_not_replace_better_draft():
    first = reply(recommended_investigations=[{"test": "CT", "guideline_chunk_id": "FAKE"}])
    worse = reply(evidence=[claim("bịa đặt một"), claim("bịa đặt hai")], red_flags=[])
    state = run_graph(FakeLLM(first, worse))
    assert state.llm_calls == 2  # the revision was no better, so there is no third call
    assert any("35 bao-năm" in s["text"] for s in state.grounded_spans)


def test_llm_can_request_more_guidelines_once():
    llm = FakeLLM(reply(guideline_query="phù hai chi dưới NT-proBNP suy tim"))
    state = run_graph(llm)
    assert nodes(state).count("retrieve") == 2
    assert len(llm.calls) == 2
    ids = [g["chunk_id"] for g in state.retrieved_guidelines]
    assert len(ids) == len(set(ids)) and len(ids) > 3
    assert ids[-1] in llm.calls[1][1]["content"]


@pytest.mark.parametrize(
    "failure, calls",
    [
        (LLMError("không kết nối được máy chủ LLM"), 1),
        (LLMOutputError("LLM không trả về JSON"), MAX_LLM_CALLS),
        ({"unexpected": "shape"}, MAX_LLM_CALLS),
        (reply(evidence=[claim("bịa đặt hoàn toàn")], red_flags=[]), 2),
        (reply(evidence=[claim("bịa đặt hoàn toàn", "NEITHER")], red_flags=[]), 2),
    ],
)
def test_unusable_llm_falls_back_to_template_and_says_so(failure, calls):
    llm = FakeLLM(failure)
    state = run_graph(llm)
    assert len(llm.calls) == calls
    assert state.reasoning_mode == "deterministic_template"
    assert "đã chuyển sang deterministic_template" in state.warnings[0]
    assert "deterministic_template" in state.differential_reasoning
    assert state.grounded_spans


def test_finding_nothing_decisive_is_an_answer_not_a_failure():
    llm = FakeLLM(
        reply(
            evidence=[claim("Bệnh nhân nam 65 tuổi", "NEITHER")],
            red_flags=[],
            differential_reasoning="Thiếu dữ kiện để phân biệt hai bệnh.",
        )
    )
    state = run_graph(llm)
    assert len(llm.calls) == 1 and state.reasoning_mode == "llm"
    assert state.grounded_spans == []
    assert "không có dữ kiện nào giúp phân biệt COPD với ASTHMA" in state.warnings[0]


def test_connection_loss_after_a_good_draft_keeps_that_draft():
    first = reply(recommended_investigations=[{"test": "CT", "guideline_chunk_id": "FAKE"}])
    state = run_graph(FakeLLM(first, LLMError("mất kết nối")))
    assert state.reasoning_mode == "llm" and state.grounded_spans


def test_no_further_call_once_time_budget_is_spent():
    llm = FakeLLM(LLMOutputError("LLM không trả về JSON"))
    graph = DiagnosticStateGraph(retriever=HybridGuidelineRetriever(), llm_client=llm, llm_budget_s=0)
    state = graph.invoke(DiagnosticGraphState("PT-9", NOTE, requested_primary="COPD"))
    assert len(llm.calls) == 1 and state.reasoning_mode == "deterministic_template"


def test_llm_cannot_silence_rule_based_red_flags():
    state = run_graph(FakeLLM(reply(red_flags=[])))
    assert any("suy hô hấp cấp" in flag for flag in state.red_flags)


def test_unknown_diagnosis_is_not_sent_to_the_llm():
    llm = FakeLLM(reply())
    state = run_graph(llm, requested_primary="UNKNOWN_DISEASE")
    assert llm.calls == [] and state.reasoning_mode == "deterministic_template"


def test_template_mode_has_no_patient_specific_text_or_planted_claims():
    for patient_id in ("PT-0044", "PT-0254"):
        graph = DiagnosticStateGraph(retriever=HybridGuidelineRetriever())
        state = graph.invoke(DiagnosticGraphState(patient_id, NOTE, requested_primary="COPD"))
        assert all(a["status"] == "verified" for a in state.claim_audits)
        assert "Đặng Thu Mai" not in state.differential_reasoning


# ------------------------------------------------------------------ API


def test_explain_endpoint_in_llm_mode(client, monkeypatch):
    from src.api.routes import agent_chat

    monkeypatch.setattr(agent_chat, "load_llm_client", lambda: FakeLLM(reply()))
    payload = {"clinical_notes": NOTE, "target_diagnosis": "COPD", "differential_diagnosis": "ASTHMA"}
    data = client.post("/api/v1/agent/explain", json=payload).json()
    assert data["reasoning_mode"] == "llm" and data["llm_model"] == "fake-llm"
    assert [step["node"] for step in data["agent_trace"]][-1] == "safety"
    for span in data["grounded_spans"]:
        assert data["display_note"][span["start_char"] : span["end_char"]] == span["text"]
    assert {audit["source_type"] for audit in data["claim_audits"]} == {"patient_note"}


def test_remote_endpoint_is_refused_and_reported(client, monkeypatch):
    monkeypatch.setenv("MCDSS_LLM_BASE_URL", "https://api.example.com/v1")
    monkeypatch.setenv("MCDSS_LLM_MODEL", "some-model")
    data = client.post("/api/v1/agent/explain", json={"clinical_notes": NOTE}).json()
    assert data["reasoning_mode"] == "deterministic_template"
    assert "MCDSS_LLM_ALLOW_REMOTE" in data["warning"]
    assert client.get("/api/v1/predict/status").json()["reasoning_mode"] == "deterministic_template"

    monkeypatch.setenv("MCDSS_LLM_ALLOW_REMOTE", "1")
    assert client.get("/api/v1/predict/status").json()["reasoning_mode"] == "llm"


# ------------------------------------------------------------------ LLM client


@pytest.mark.parametrize(
    "url, local",
    [
        ("http://localhost:11434/v1", True),
        ("http://127.0.0.1:8000/v1", True),
        ("http://[::1]:8000/v1", True),
        ("http://192.168.1.20:8000/v1", True),
        ("http://ollama:11434/v1", True),
        ("http://host.docker.internal:11434/v1", True),
        ("https://api.openai.com/v1", False),
        ("http://8.8.8.8/v1", False),
        ("http://localhost.example.com/v1", False),
        ("not a url", False),
    ],
)
def test_is_local_endpoint(url, local):
    assert is_local_endpoint(url) is local


def test_llm_mode_defaults_to_local_ollama(monkeypatch):
    monkeypatch.delenv("MCDSS_LLM_BASE_URL", raising=False)
    monkeypatch.delenv("MCDSS_LLM_MODEL", raising=False)
    assert load_llm_client().model == DEFAULT_MODEL
    assert is_local_endpoint(DEFAULT_BASE_URL)
    monkeypatch.setenv("MCDSS_LLM_MODEL", "other-model")
    assert load_llm_client().model == "other-model"


@pytest.mark.parametrize("value", ["", "off", " OFF "])
def test_llm_mode_can_be_switched_off(monkeypatch, value):
    monkeypatch.setenv("MCDSS_LLM_BASE_URL", value)
    assert load_llm_client() is None


def test_custom_llm_server_needs_a_model(monkeypatch):
    monkeypatch.setenv("MCDSS_LLM_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.delenv("MCDSS_LLM_MODEL", raising=False)
    with pytest.raises(LLMError, match="MCDSS_LLM_MODEL"):
        load_llm_client()


def test_parse_json_object_tolerates_wrapping():
    assert parse_json_object('<think>{"no": 1}</think>\n```json\n{"a": {"b": 2}}\n```') == {"a": {"b": 2}}
    for bad in ("", "không có gì", '{"a": '):
        with pytest.raises(LLMOutputError):
            parse_json_object(bad)


def completion(content):
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


def make_client(handler):
    return OpenAICompatibleClient(
        "http://localhost:1/v1/", "m", api_key="secret", transport=httpx.MockTransport(handler)
    )


def test_client_retries_without_schema_when_server_rejects_it():
    seen = []

    def handler(request):
        body = json.loads(request.content)
        seen.append(body)
        assert str(request.url) == "http://localhost:1/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer secret"
        return httpx.Response(400) if "response_format" in body else completion('{"ok": true}')

    assert make_client(handler).generate_json([], {"type": "object"}, 5) == {"ok": True}
    assert len(seen) == 2


def test_client_turns_transport_problems_into_llm_error():
    def refuse(request):
        raise httpx.ConnectError("refused")

    def stall(request):
        raise httpx.ReadTimeout("slow")

    for handler in (refuse, stall, lambda r: httpx.Response(500), lambda r: httpx.Response(200, json={})):
        with pytest.raises(LLMError):
            make_client(handler).generate_json([], {}, 5)


# ------------------------------------------------------------------ triage and safety rules


def test_select_hypotheses_priority():
    probabilities = {"copd": 0.2, "HEART_FAILURE": 0.7}
    assert select_hypotheses(NOTE, probabilities, "ASTHMA") == ("HEART_FAILURE", "COPD")
    assert select_hypotheses(NOTE, None, "pneumonia") == ("PNEUMONIA", "COPD")
    assert select_hypotheses("Triệu chứng phù hợp với dị ứng") == ("ASTHMA", "COPD")
    assert select_hypotheses("Phù hai chi dưới") == ("HEART_FAILURE", "COPD")


@pytest.mark.parametrize(
    "note, expected",
    [
        ("Nhịp thở 34 lần/phút", 1),
        ("RR: 18, SpO2: 97%", 0),
        ("Khạc bọt hồng", 1),
        ("Đau ngực bóp nghẹt lan lên cằm", 1),
        ("Không có dấu hiệu đau ngực kiểu bóp nghẹt", 0),
        ("Bệnh nhân lơ mơ; không sốt", 1),
        ("Patient denies chest pain radiating to the arm", 0),
    ],
)
def test_audit_red_flags(note, expected):
    assert len(audit_red_flags(note)) == expected


def test_negation_stays_inside_its_clause():
    note = "Không sốt. Ho đờm mủ, nhiệt độ 37.5 độ; denies orthopnea but reports cough"
    assert is_negated(note, note.index("sốt"))
    assert not is_negated(note, note.index("Ho đờm"))
    assert is_negated(note, note.index("orthopnea"))
    assert not is_negated(note, note.index("cough"))

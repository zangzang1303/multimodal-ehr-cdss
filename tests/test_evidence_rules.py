"""Rules that file note sentences under H1 or H2 in deterministic_template mode."""

import json
from pathlib import Path

import pytest

from src.agent.diagnostic_agent import template_claims
from src.agent.evidence_rules import category_label, classify_sentence
from src.api.routes import agent_chat

GUIDELINES = Path(__file__).resolve().parents[1] / "data" / "guidelines"
HF, PNA, COPD, ASTHMA = "HEART_FAILURE", "PNEUMONIA", "COPD", "ASTHMA"


def side(sentence, h1, h2):
    """The disease a sentence is filed under, or None."""
    return {"supporting": h1, "counter": h2, "neutral": None}[classify_sentence(sentence, h1, h2)[0]]


@pytest.mark.parametrize(
    "sentence, pair, expected",
    [
        ("Orthopnea at night", (HF, COPD), HF),
        ("Khó thở khi nằm, phải kê ba gối", (HF, PNA), HF),
        ("Long smoking history with chronic cough", (HF, COPD), COPD),
        ("Ho đờm mủ xanh", (PNA, HF), PNA),
        ("FEV1/FVC = 0.58 sau thử thuốc giãn phế quản", (COPD, ASTHMA), COPD),
        ("Viêm mũi dị ứng theo mùa", (ASTHMA, COPD), ASTHMA),
        # denied findings
        ("Không sốt, không ho đờm", (PNA, HF), HF),
        ("Denies fever, orthopnea or edema", (HF, COPD), COPD),
        ("Edema: none", (HF, COPD), COPD),
        ("Lifelong non-smoker", (PNA, COPD), PNA),
        ("Smoking status: NEVER", (ASTHMA, COPD), ASTHMA),
        ("Hút thuốc lá: không", (ASTHMA, COPD), ASTHMA),
        # measurements on both sides of a cut-off, and between them
        ("NT-proBNP 4,200 pg/mL", (HF, COPD), HF),
        ("NT-proBNP: 60 pg/mL", (HF, COPD), COPD),
        ("NT-proBNP 300 pg/mL", (HF, COPD), None),
        ("LVEF 30%", (HF, COPD), HF),
        ("LVEF 60%", (HF, COPD), None),  # preserved EF does not rule out heart failure
        ("Temp: 39.1 C", (PNA, ASTHMA), PNA),
        ("Hút thuốc lá 5 bao-năm", (COPD, ASTHMA), None),
        # shared, conflicting, irrelevant or hypothetical
        ("Khò khè hai phổi", (ASTHMA, COPD), None),
        ("Đờm chuyển vàng đục", (COPD, PNA), None),
        ("Sốt cao kèm phù hai chân", (PNA, HF), None),
        ("No fever, leg edema for two weeks", (HF, ASTHMA), None),
        ("Dị ứng penicillin", (ASTHMA, COPD), None),
        ("Triệu chứng phù hợp với chẩn đoán", (HF, COPD), None),
        ("Return if fever develops", (PNA, COPD), None),
        ("Đã mổ ruột thừa", (ASTHMA, COPD), None),
    ],
)
def test_side_and_its_mirror(sentence, pair, expected):
    """Swapping H1 and H2 must not change the disease a sentence points to."""
    assert side(sentence, *pair) == expected
    assert side(sentence, *reversed(pair)) == expected


def test_disease_aliases_and_labels():
    assert side("Orthopnea", "CONGESTIVE_HEART_FAILURE", COPD) == "CONGESTIVE_HEART_FAILURE"
    assert category_label("supporting", "CONGESTIVE_HEART_FAILURE", COPD) == "Gợi ý Suy tim"
    assert category_label("counter", HF, COPD) == "Gợi ý COPD"
    assert category_label("neutral", HF, COPD) == "Chưa phân loại"


def test_template_claims_finds_evidence_late_in_the_note():
    filler = [f"Câu hành chính không liên quan số {i}" for i in range(6)]
    claims = template_claims("\n".join([*filler, "Phù hai chi dưới", "Hút thuốc lá 40 bao-năm"]), HF, COPD)
    assert [c["category"] for c in claims] == ["neutral", "neutral", "supporting", "counter"]
    assert "phù" in claims[2]["reason"] and "cần bác sĩ xác nhận" in claims[2]["reason"]


def explain(client, note):
    response = client.post(
        "/api/v1/agent/explain",
        json={"clinical_notes": note, "calibrated_probabilities": {HF: 0.6, COPD: 0.4}},
    )
    assert response.status_code == 200
    return response.json()


def test_explain_files_orthopnea_under_heart_failure(client):
    data = explain(client, "Orthopnea at night. Long smoking history with chronic cough. Right knee replacement.")
    assert [(s["category"], s["label"]) for s in data["grounded_spans"]] == [
        ("supporting", "Gợi ý Suy tim"),
        ("counter", "Gợi ý COPD"),
        ("neutral", "Chưa phân loại"),
    ]
    assert data["has_insufficient_evidence"] is False


def test_explain_reports_unclassified_notes_as_insufficient(client):
    data = explain(client, "Right knee replacement two years ago. Wears glasses for myopia.")
    assert data["status"] == "insufficient_evidence"
    assert {s["category"] for s in data["grounded_spans"]} == {"neutral"}


def test_source_is_verified_only_when_the_file_says_so(client):
    corpus = {c["chunk_id"]: c["source_verified"] for c in agent_chat.get_retriever().corpus}
    recorded = {
        raw["chunk_id"]: bool((raw.get("metadata") or {}).get("source_verified", False))
        for path in GUIDELINES.glob("*.json")
        for raw in json.loads(path.read_text(encoding="utf-8"))
    }
    assert corpus == recorded
    assert False in recorded.values()

    data = explain(client, "Orthopnea at night.")
    assert {g["chunk_id"]: g["source_verified"] for g in data["guideline_references"]}.items() <= recorded.items()
    # Verification status is reported per guideline (source_verified), not in the general warning.
    assert not any(g["chunk_id"] in (data["warning"] or "") for g in data["guideline_references"])
    assert data["recommended_investigations"]

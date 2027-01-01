"""Triage rules shared by /agent/explain and the diagnostic graph."""

import pytest

from src.agent.diagnostic_agent import SENTENCE_BOUNDARY
from src.agent.triage_rules import build_guideline_query, detect_red_flags


def test_guideline_query_uses_vietnamese_disease_names():
    query = build_guideline_query("HEART_FAILURE", "PNEUMONIA")
    assert "suy tim" in query and "viêm phổi" in query
    assert "HEART_FAILURE" not in query
    assert "UNKNOWN_LABEL" in build_guideline_query("UNKNOWN_LABEL", "COPD")


@pytest.mark.parametrize(
    "note, expected",
    [
        ("SpO2: 97.3%, BP: 106.2/78.0 mmHg", 0),
        ("SpO2: 85%", 1),
        ("SpO2 < 88%", 1),
        ("SpO2: 88%", 0),
        ("BP: 82/50 mmHg", 1),
        ("Huyết áp 120/80 mmHg, WBC < 90", 0),
        ("Bệnh nhân tím tái, tụt huyết áp", 2),
        ("Bệnh nhân không tím tái, không tụt huyết áp", 0),
    ],
)
def test_red_flags(note, expected):
    assert len(detect_red_flags(note)) == expected


def test_sentence_boundary_keeps_titles_and_decimals():
    parts = [p.strip() for p in SENTENCE_BOUNDARY.split("Seen by Mrs. Lan. Temp 37.5 C. Stable")]
    assert parts == ["Seen by Mrs. Lan", "Temp 37.5 C", "Stable"]

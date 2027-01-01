"""Deterministic triage rules shared by the /agent/explain route and the diagnostic graph."""

import re
from typing import List

# The guideline corpus is Vietnamese, so the retrieval query names diseases in Vietnamese.
GUIDELINE_QUERY_NAMES = {
    "ASTHMA": "hen phế quản",
    "COPD": "COPD",
    "HEART_FAILURE": "suy tim",
    "CONGESTIVE_HEART_FAILURE": "suy tim",
    "PNEUMONIA": "viêm phổi",
    "COMMUNITY_ACQUIRED_PNEUMONIA": "viêm phổi",
}

SPO2_CRITICAL = 88.0
SYSTOLIC_CRITICAL = 90.0

_SPO2 = re.compile(r"\bspo2\s*(?:là|is|at|of)?\s*([:=<]?)\s*(\d{2,3}(?:[.,]\d+)?)", re.IGNORECASE)
_BLOOD_PRESSURE = re.compile(
    r"\b(?:bp|huyết áp|ha)\s*[:=]?\s*(\d{2,3}(?:[.,]\d+)?)\s*/\s*\d{2,3}", re.IGNORECASE
)
_LOW_BLOOD_PRESSURE = re.compile(r"huyết áp[^.,;\n]{0,30}<\s*90|(?<!không )tụt huyết áp", re.IGNORECASE)
_CYANOSIS = re.compile(r"(?<!không )tím tái", re.IGNORECASE)


def _number(text: str) -> float:
    return float(text.replace(",", "."))


def build_guideline_query(top1: str, top2: str) -> str:
    """Retrieval query for a pair of hypotheses; unknown labels are used as they are."""
    first = GUIDELINE_QUERY_NAMES.get(top1, top1)
    second = GUIDELINE_QUERY_NAMES.get(top2, top2)
    return f"tiêu chuẩn chẩn đoán phân biệt {first} và {second} triệu chứng khó thở ho đờm"


def detect_red_flags(note: str) -> List[str]:
    """Flag critical oxygen saturation and hypotension from the values written in the note."""
    flags: List[str] = []
    low_spo2 = any(
        _number(value) < SPO2_CRITICAL or (sign == "<" and _number(value) <= SPO2_CRITICAL)
        for sign, value in _SPO2.findall(note)
    )
    if low_spo2 or _CYANOSIS.search(note):
        flags.append("Cảnh báo suy hô hấp cấp nguy kịch: Độ bão hòa oxy giảm nghiêm trọng.")
    low_pressure = any(_number(v) < SYSTOLIC_CRITICAL for v in _BLOOD_PRESSURE.findall(note))
    if low_pressure or _LOW_BLOOD_PRESSURE.search(note):
        flags.append("Cảnh báo huyết động: Nguy cơ sốc hoặc tụt huyết áp cấp.")
    return flags

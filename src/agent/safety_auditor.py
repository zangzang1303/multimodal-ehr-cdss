"""
Red-flag auditor (Agent 4): deterministic emergency rules read from the note itself.

These rules always run, whatever the reasoner says. An LLM may add flags, never remove them.
"""

import re
from typing import List

from src.agent.triage_rules import detect_red_flags

RESPIRATORY_RATE_HIGH = 30
RESPIRATORY_RATE_LOW = 10

_CLAUSE_BREAK = re.compile(r"[;\n]|\.(?!\d)|\b(?:nhưng|tuy nhiên|but|however)\b", re.IGNORECASE)
_NEGATION = re.compile(
    r"\b(?:không(?! khí)|chưa|loại trừ|âm tính|no|not|never|denies|denied|without|absence of|negative for)\b",
    re.IGNORECASE,
)
_RESPIRATORY_RATE = re.compile(
    r"\b(?:rr|respiratory rate|resp(?:irations)?|nhịp thở|tần số thở)\s*(?:là|is|of)?\s*[:=]?\s*(\d{1,2})\b",
    re.IGNORECASE,
)
_SIGNS = (
    (
        "Cảnh báo nghi phù phổi cấp",
        re.compile(r"bọt hồng|pink[, ]+froth\w*", re.IGNORECASE),
    ),
    (
        "Cảnh báo nghi hội chứng vành cấp",
        re.compile(
            r"đau (?:thắt )?ngực[^.;\n]{0,60}(?:bóp nghẹt|lan (?:lên|ra|xuống|sang))"
            r"|chest pain[^.;\n]{0,60}radiat\w+",
            re.IGNORECASE,
        ),
    ),
    (
        "Cảnh báo rối loạn ý thức",
        re.compile(r"\b(?:lơ mơ|li bì|lú lẫn|ngủ gà|hôn mê|obtunded|unresponsive|comatose)\b", re.IGNORECASE),
    ),
    (
        "Cảnh báo gắng sức hô hấp nặng",
        re.compile(r"thở nghịch thường|lồng ngực im lặng|paradoxical breathing|silent chest", re.IGNORECASE),
    ),
)


def is_negated(note: str, start: int) -> bool:
    """True when a negation cue precedes position ``start`` inside the same clause."""
    clause_start = 0
    for match in _CLAUSE_BREAK.finditer(note, 0, start):
        clause_start = match.end()
    return _NEGATION.search(note, clause_start, start) is not None


def audit_red_flags(note: str) -> List[str]:
    flags = detect_red_flags(note)
    for match in _RESPIRATORY_RATE.finditer(note):
        rate = int(match.group(1))
        if rate > RESPIRATORY_RATE_HIGH or rate < RESPIRATORY_RATE_LOW:
            flags.append(f"Cảnh báo nhịp thở nguy hiểm: {rate} lần/phút.")
            break
    for title, pattern in _SIGNS:
        match = next((m for m in pattern.finditer(note) if not is_negated(note, m.start())), None)
        if match:
            flags.append(f"{title}: “{match.group(0)}”.")
    return flags

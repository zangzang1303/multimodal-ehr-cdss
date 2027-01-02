"""
Rules that file a note sentence under one of two hypotheses (``deterministic_template`` mode).

Each rule says which diseases a finding makes more (+1) or less (-1) likely. A sentence is filed under
H1 or H2 only when its findings separate the two and all point the same way; otherwise it stays
``neutral``. Values between two cut-offs, and findings both diseases share, are left undecided on
purpose: a wrong side misleads the reader more than no side.

These are textbook associations and have not been reviewed by a clinician. They do not weigh the
evidence and do not make a diagnosis.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Dict, Iterator, Optional, Tuple

from src.agent.safety_auditor import is_negated

SUPPORTING, COUNTER, NEUTRAL = "supporting", "counter", "neutral"

_ALIASES = {
    "CONGESTIVE_HEART_FAILURE": "HEART_FAILURE",
    "COMMUNITY_ACQUIRED_PNEUMONIA": "PNEUMONIA",
}
SHORT_NAMES = {
    "ASTHMA": "Hen phế quản",
    "COPD": "COPD",
    "HEART_FAILURE": "Suy tim",
    "PNEUMONIA": "Viêm phổi",
}

Votes = Dict[str, int]
HF, PNA, COPD, ASTHMA = "HEART_FAILURE", "PNEUMONIA", "COPD", "ASTHMA"


def short_name(disease: str) -> str:
    return SHORT_NAMES.get(_ALIASES.get(disease, disease), disease)


def category_label(category: str, h1: str, h2: str) -> str:
    """Badge text: names the disease instead of 'supporting' / 'counter'."""
    if category == NEUTRAL:
        return "Chưa phân loại"
    return f"Gợi ý {short_name(h1 if category == SUPPORTING else h2)}"


@dataclass(frozen=True)
class Finding:
    name: str
    pattern: re.Pattern
    present: Votes
    absent: Optional[Votes] = None  # None: the absence of this finding says nothing


@dataclass(frozen=True)
class Measurement:
    """``pattern`` captures a number; ``votes`` turns it into votes, or {} when it is not decisive."""

    name: str
    pattern: re.Pattern
    votes: Callable[[float, str], Votes]


def _finding(name: str, pattern: str, present: Votes, absent: Optional[Votes] = None) -> Finding:
    return Finding(name, re.compile(pattern, re.IGNORECASE), present, absent)


_FINDINGS: Tuple[Finding, ...] = (
    # Heart failure
    _finding(
        "khó thở khi nằm / kịch phát về đêm",
        r"khó thở (?:khi|lúc) nằm|khó thở kịch phát|phải kê \S+ gối|orthopn(?:o)?ea"
        r"|paroxysmal nocturnal|\bPND\b|\b(?:two|three|four|[234]) pillows",
        {HF: 1},
        {HF: -1},
    ),
    _finding(
        "phù",
        r"\bphù\b(?! hợp| nề| mạch| não| gai)|(?<!macular )(?<!cerebral )(?<!brain )\bo?edema\b",
        {HF: 1},
        {HF: -1},
    ),
    _finding("tĩnh mạch cổ nổi", r"tĩnh mạch cổ nổi|jugular ven\w+ disten\w+|\bJVD\b", {HF: 1}),
    _finding(
        "bóng tim to / ứ huyết phổi trên X-quang",
        r"bóng tim to|tái phân bố tuần hoàn phổi|kerley|cardiomegaly|(?:pulmonary )?vascular congestion",
        {HF: 1},
    ),
    _finding(
        "bệnh cơ tim / nhồi máu cơ tim cũ",
        r"nhồi máu cơ tim cũ|(?:tiền sử|từng) nhồi máu cơ tim|bệnh cơ tim|cardiomyopathy"
        r"|(?:prior|previous|old|history of) myocardial infarction",
        {HF: 1},
    ),
    _finding(
        "đáp ứng với lợi tiểu",
        r"(?:cải thiện|đỡ|giảm)[^.;]{0,30}(?:furosemid|lợi tiểu)"
        r"|(?:improv|reliev|resolv)\w*[^.;]{0,30}(?:furosemide|diure\w+)",
        {HF: 1},
    ),
    _finding("tăng cân nhanh", r"tăng (?:cân )?\d+ ?kg trong (?:vòng )?\S+ (?:ngày|tuần)", {HF: 1}),
    _finding(
        "siêu âm tim bình thường",
        r"siêu âm tim (?:hoàn toàn )?bình thường|normal echocardiogra\w+|echocardiogram (?:is |was )?normal",
        {HF: -1},
    ),
    # Pneumonia
    _finding(
        "sốt",
        r"\bsốt\b(?! xuất huyết| rét)|(?<!hay )(?<!rheumatic )\bfever\b|(?<!a)\bfebrile\b",
        {PNA: 1},
        {PNA: -1},
    ),
    _finding("không sốt", r"\bafebrile\b", {PNA: -1}),
    _finding("rét run", r"rét run|\brigors?\b|shaking chills", {PNA: 1}),
    _finding("đờm gỉ sắt", r"gỉ sắt|rust[- ]?colou?red", {PNA: 1}),
    _finding(
        # Also a sign of a COPD exacerbation (GOLD), so it does not separate those two.
        "đờm mủ / đờm đục",
        r"đờm (?:\S+ )?(?:mủ|đục|vàng|xanh)|purulent",
        {PNA: 1, COPD: 1},
        {PNA: -1},
    ),
    _finding(
        "đông đặc / thâm nhiễm phổi",
        r"đông đặc|thâm nhiễm (?:phổi|phế nang|mới)|đám mờ|consolidation|\binfiltrates?\b",
        {PNA: 1},
        {PNA: -1},
    ),
    _finding("đau ngực kiểu màng phổi", r"đau (?:ngực )?kiểu màng phổi|pleuritic", {PNA: 1}),
    _finding(
        "X-quang phổi bình thường",
        r"x[- ]?quang(?: (?:tim|phổi|ngực|lồng ngực))* (?:hoàn toàn )?bình thường"
        r"|(?:chest )?x-?ray (?:is |was )?(?:clear|normal|unremarkable)",
        {PNA: -1},
    ),
    # COPD
    _finding(
        "không hút thuốc",
        r"\bnon-?smoker|never[- ]smok\w+|smok\w*(?: status)?\s*[:=]?\s*never",
        {COPD: -1},
    ),
    _finding("khí phế thũng", r"khí phế thũng|emphysema", {COPD: 1}),
    _finding("lồng ngực hình thùng", r"lồng ngực hình thùng|barrel[- ]chest", {COPD: 1}),
    _finding("đang dùng thuốc nền COPD", r"tiotropium|umeclidinium|glycopyrronium", {COPD: 1}),
    _finding(
        "ho khạc đờm mạn tính",
        r"khạc đờm[^.;]{0,40}(?:hằng ngày|hàng ngày|mạn tính|nhiều năm)"
        r"|chronic (?:productive cough|bronchitis)",
        {COPD: 1},
    ),
    _finding(
        # Slow progression also fits chronic heart failure, so it only separates these from the others.
        "khó thở tăng dần nhiều năm",
        r"khó thở[^.;]{0,30}tăng dần[^.;]{0,20}năm|progressive dyspn(?:o)?ea over[^.;]{0,20}years",
        {COPD: 1, HF: 1},
    ),
    _finding("không có bệnh phổi mạn", r"bệnh phổi mạn|chronic lung disease", {}, {COPD: -1}),
    # Asthma
    _finding("khò khè / ran rít", r"khò khè|thở rít|ran (?:rít|ngáy)|wheez\w*", {ASTHMA: 1, COPD: 1}),
    _finding(
        # Atopy only. A drug or food allergy is not a sign of asthma.
        "cơ địa dị ứng / chàm",
        r"viêm mũi dị ứng|dị ứng theo mùa|cơ địa dị ứng|\bchàm\b|eczema|atop(?:y|ic)|allergic rhinitis|hay fever"
        r"|tiền sử dị ứng(?= ?(?:[,.;]|$|hay |hoặc |và ))",
        {ASTHMA: 1},
        {ASTHMA: -1},
    ),
    _finding(
        "khởi phát khi tiếp xúc dị nguyên",
        r"(?:tiếp xúc|hít(?: phải)?)[^.;]{0,15}(?:lông (?:chó|mèo|thú)|phấn hoa|bụi(?! (?:nghề|than|silic|mịn|phổi)))"
        r"|(?:exposure to|triggered by)[^.;]{0,20}(?:dander|pollen|dust mites?|cats?|dogs?)\b",
        {ASTHMA: 1},
    ),
    _finding(
        "triệu chứng từng cơn, có khoảng khỏe hẳn",
        r"(?:khó thở|khò khè|\bho\b)[^.;]{0,20}từng cơn|hết hẳn giữa các (?:đợt|cơn)"
        r"|(?:symptom-free|asymptomatic) between",
        {ASTHMA: 1},
    ),
    _finding(
        "triệu chứng hô hấp từ nhỏ",
        r"(?:khó thở|khò khè)[^.;]{0,30}từ (?:nhỏ|bé)|wheez\w*[^.;]{0,30}since childhood",
        {ASTHMA: 1},
    ),
    _finding(
        "gia đình có người bị hen",
        r"\b(?:bố|mẹ|cha|anh|chị|em|gia đình)[^.;,]{0,15}(?:bị|mắc|có người) hen|family history of asthma",
        {ASTHMA: 1},
    ),
    _finding(
        "đáp ứng với thuốc giãn phế quản",
        r"(?:hết|đỡ|giảm|cải thiện)[^.;]{0,30}(?:salbutamol|ventolin|thuốc giãn phế quản)"
        r"|(?:improv|reliev|resolv)\w*[^.;]{0,40}(?:albuterol|salbutamol|bronchodilator)",
        {ASTHMA: 1},
    ),
)

_N = r"(\d+(?:[.,]\d+)*)"
_IS = r"\s*(?:là|is|of|was|trở về)?\s*[:=]?\s*"


def _between(low: float, below: Votes, high: float, at_least: Votes) -> Callable[[float, str], Votes]:
    """Votes for a value under ``low`` or from ``high`` up; nothing in the grey zone between them."""
    return lambda value, _: below if value < low else at_least if value >= high else {}


def _fev1_fvc(value: float, sentence: str) -> Votes:
    ratio = value / 100 if value > 1.5 else value
    after_bronchodilator = re.search(r"sau|post", sentence, re.IGNORECASE) is not None
    if ratio >= 0.70:
        return {COPD: -1} if after_bronchodilator else {}
    return {COPD: 1} if after_bronchodilator else {COPD: 1, ASTHMA: 1}


_MEASUREMENTS: Tuple[Measurement, ...] = tuple(
    Measurement(name, re.compile(pattern, re.IGNORECASE), votes)
    for name, pattern, votes in (
        # Cut-offs quoted in data/guidelines: ESC (natriuretic peptides, LVEF), GOLD (FEV1/FVC), GINA (FEV1, PEF).
        ("NT-proBNP", rf"NT-?\s?proBNP{_IS}{_N}", _between(125, {HF: -1}, 450, {HF: 1})),
        ("BNP", rf"(?<!pro)\bBNP{_IS}{_N}", _between(35, {HF: -1}, 100, {HF: 1})),
        (
            # A normal ejection fraction does not rule out heart failure (HFpEF): no vote.
            "phân suất tống máu",
            rf"(?:phân suất tống máu|ejection fraction|\bLVEF|\bEF){_IS}{_N}",
            lambda value, _: {HF: 1} if 1 < value <= 40 else {},
        ),
        ("FEV1/FVC", rf"FEV1\s?/\s?FVC(?: (?:sau|post)[^\d.;]{{0,40}})?{_IS}{_N}", _fev1_fvc),
        (
            "FEV1 sau giãn phế quản",
            rf"FEV1 (?:tăng|increased(?: by)?|improved(?: by)?) {_N} ?%",
            lambda value, _: {ASTHMA: 1 if value > 12 else -1},
        ),
        (
            "dao động lưu lượng đỉnh",
            rf"(?:lưu lượng đỉnh|PEF|peak flow)[^\d.;]{{0,30}}(?:dao động|biến thiên|varia\w+)[^\d.;]{{0,15}}{_N} ?%",
            lambda value, _: {ASTHMA: 1} if value > 10 else {},
        ),
        ("FeNO", rf"\bFeNO{_IS}{_N}", lambda value, _: {ASTHMA: 1} if value >= 50 else {}),
        (
            "bạch cầu ái toan",
            rf"(?:ái toan|eosinophils?(?: count)?)(?: trong máu| máu)?{_IS}{_N} ?(?:/|tế bào|cells)",
            lambda value, _: {ASTHMA: 1} if value >= 300 else {},
        ),
        # Common laboratory cut-offs, not taken from the guideline corpus.
        ("procalcitonin", rf"procalcitonin{_IS}{_N}", lambda v, _: {PNA: 1} if v >= 0.5 else {}),
        ("CRP", rf"(?:\bCRP|C-reactive protein){_IS}{_N}", _between(10, {PNA: -1}, 100, {PNA: 1})),
        (
            # GOLD: more than 10 pack-years is a relevant exposure; less is not decisive.
            "hút thuốc (bao-năm)",
            rf"{_N}[- ]?(?:bao[- ]năm|pack[- ]?years?)",
            lambda value, _: {COPD: 1} if value >= 10 else {},
        ),
        (
            "thân nhiệt",
            rf"(?:nhiệt độ|thân nhiệt|temp(?:erature)?){_IS}{_N} ?(?:°|độ|C\b)",
            lambda value, _: {PNA: 1} if 38 <= value <= 43 else {},
        ),
    )
)
_SMOKING = _finding(
    "hút thuốc",
    r"hút thuốc(?: lá)?|(?<!non-)(?<!never )(?<!never-)\bsmok(?:er|ed|es|ing)\b(?! cessation)(?![^.;,]{0,12}\b(?:never|none)\b)",
    {COPD: 1},
    {COPD: -1},
)
_PACK_YEARS = re.compile(r"bao[- ]năm|pack[- ]?years?", re.IGNORECASE)

# Advice ("return if fever develops") is not a finding of this patient.
_CONDITIONAL = re.compile(r"\b(?:nếu|if|should you|watch for)\b", re.IGNORECASE)
_DENIED_AFTER = re.compile(
    r"\s*(?:\(-\)|[:=]\s*(?:không|no|none|absent|negative|denied|âm tính)\b|(?:is |was )?absent\b)",
    re.IGNORECASE,
)
_LIST_END = re.compile(r"\b(?:or|nor|hoặc|hay)\b", re.IGNORECASE)
_THOUSANDS = re.compile(r"\d{1,3}(?:[.,]\d{3})+")


def _number(text: str) -> float:
    """'0,55' -> 0.55 and '4,200' -> 4200. No value used here has exactly three decimals."""
    if _THOUSANDS.fullmatch(text) and not text.startswith("0"):
        return float(re.sub(r"[.,]", "", text))
    return float(text.replace(",", ".")) if text.count(",") + text.count(".") <= 1 else float("nan")


def _polarity(sentence: str, match: re.Match) -> Optional[bool]:
    """True: the finding is present. False: the note denies it. None: the wording is ambiguous."""
    start = match.start()
    if _DENIED_AFTER.match(sentence, match.end()):
        return False
    if not is_negated(sentence, start):
        return True
    comma = sentence.rfind(",", 0, start) + 1
    if is_negated(sentence[comma:], start - comma):
        return False
    # "Denies fever, eczema or rhinitis" denies all three; in "No fever, leg edema" the second part
    # may well be present.
    return False if _LIST_END.search(sentence, comma) else None


def _votes(sentence: str) -> Iterator[Tuple[str, Votes]]:
    findings = _FINDINGS if _PACK_YEARS.search(sentence) else (*_FINDINGS, _SMOKING)
    for finding in findings:
        for match in finding.pattern.finditer(sentence):
            polarity = _polarity(sentence, match)
            if polarity:
                yield finding.name, finding.present
            elif polarity is False and finding.absent:
                yield f"không có {finding.name}", finding.absent
    for measurement in _MEASUREMENTS:
        for match in measurement.pattern.finditer(sentence):
            votes = measurement.votes(_number(match.group(1)), sentence)
            yield f"{measurement.name} {match.group(1)}", votes


def classify_sentence(sentence: str, h1: str, h2: str) -> Tuple[str, Optional[str]]:
    """(category, names of the findings that decided it). The names are None when ``neutral``."""
    first, second = _ALIASES.get(h1, h1), _ALIASES.get(h2, h2)
    if _CONDITIONAL.search(sentence):
        return NEUTRAL, None
    names: Dict[str, None] = {}
    sides = set()
    for name, votes in _votes(sentence):
        balance = votes.get(first, 0) - votes.get(second, 0)
        if balance:
            names[name] = None
            sides.add(SUPPORTING if balance > 0 else COUNTER)
    if len(sides) != 1:
        return NEUTRAL, None
    return sides.pop(), ", ".join(names)

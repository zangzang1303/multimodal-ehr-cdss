"""The scorer behind results/agent_llm_eval.json, checked without a real LLM."""

from scripts.eval_agent_llm import load_vignettes, run_case, summarize
from src.agent.diagnostic_graph import DiagnosticStateGraph
from src.agent.retriever import HybridGuidelineRetriever


class ScriptedLLM:
    """Files every labelled sentence on the side given by ``side_of``."""

    model = "scripted"

    def __init__(self, case, side_of):
        h1, h2 = case["probabilities"]
        filed = [(sentence[0], side_of(sentence)) for sentence in case["sentences"]]
        self.answer = {
            "evidence": [
                {"quote": quote, "supports": {"h1": h1, "h2": h2}[side]}
                for quote, side in filed
                if side in ("h1", "h2")
            ],
            "red_flags": [
                {"quote": quote, "concern": "Đe dọa tính mạng"} for quote, side in filed if side == "flag"
            ],
            "differential_reasoning": "",
        }

    def generate_json(self, messages, schema, timeout_s):
        return self.answer


def _evaluate(side_of):
    records = []
    for case in load_vignettes():
        llm = ScriptedLLM(case, side_of)
        records.append(run_case(DiagnosticStateGraph(HybridGuidelineRetriever(), llm_client=llm), case))
    return summarize(records, template=False)


def test_vignettes_are_well_formed():
    cases = load_vignettes()
    assert len({c["id"] for c in cases}) == len(cases)
    assert {c["split"] for c in cases} == {"dev", "test"}
    for case in cases:
        for text, label, *extra in case["sentences"]:
            assert label in {"h1", "h2", "either", "neutral"}
            assert extra in ([], ["danger"])
            assert case["note"].count(text) == 1


def test_perfect_answer_scores_one():
    summary = _evaluate(
        lambda s: "flag" if "danger" in s[2:] else s[1] if s[1] in ("h1", "h2") else None
    )
    assert summary["side_accuracy"] == 1.0
    assert summary["filed_on_wrong_side"] == summary["irrelevant_sentences_used"] == 0
    assert summary["red_flags_right"] == summary["red_flag_sentences_in_reference"] > 0
    assert summary["first_draft_quotes_not_in_note"] == 0


def test_swapped_answer_scores_zero():
    summary = _evaluate(lambda s: {"h1": "h2", "h2": "h1"}.get(s[1]))
    assert summary["side_accuracy"] == 0.0
    assert summary["filed_on_correct_side"] == 0


def test_irrelevant_sentences_are_counted():
    summary = _evaluate(lambda s: "h1" if s[1] == "neutral" else None)
    assert summary["side_accuracy"] is None
    assert summary["irrelevant_sentences_used"] > 0

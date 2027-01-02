"""
Evaluate the LLM mode of the agent graph behind /api/v1/agent/explain.

    python scripts/eval_agent_llm.py --model qwen3:4b-instruct --base-url http://localhost:11434/v1
    python scripts/eval_agent_llm.py --template            # same scoring for deterministic_template

Two case sets:
- vignettes: data/agent_llm_vignettes.json. Every sentence carries the hypothesis it favours, so the
  side on which the agent files a quote can be scored automatically.
- notes: real hold-out notes. Most of them hold few findings about the four diseases and there is no
  sentence-level reference, so only process metrics are computed. The answers quote the notes, which
  are not in git: save them with --notes-output outside the repository to read them.

The score covers which side a quote is filed under. It does not judge the written interpretation;
read the saved ``cases`` for that.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.agent.diagnostic_graph import DiagnosticGraphState, DiagnosticStateGraph  # noqa: E402
from src.agent.llm_client import OpenAICompatibleClient, is_local_endpoint  # noqa: E402
from src.agent.retriever import build_default_retriever  # noqa: E402

VIGNETTES = REPO_ROOT / "data" / "agent_llm_vignettes.json"
HOLDOUT = REPO_ROOT / "data" / "processed_rebuilt_strict" / "test.parquet"
HOLDOUT_PROBS = REPO_ROOT / "data" / "holdout_predictions.npz"
CLASSES = ("ASTHMA", "COPD", "HEART_FAILURE", "PNEUMONIA")
SIDE = {"supporting": "h1", "counter": "h2"}


def load_vignettes() -> List[Dict[str, Any]]:
    return [
        {
            "id": case["id"],
            "split": case["split"],
            "note": "\n".join(sentence[0] for sentence in case["sentences"]),
            "probabilities": dict(zip((case["h1"], case["h2"]), case["p"])),
            "sentences": case["sentences"],
        }
        for case in json.loads(VIGNETTES.read_text(encoding="utf-8"))["cases"]
    ]


def load_notes(limit: int) -> List[Dict[str, Any]]:
    """Notes with the longest free text first: the others share one template without findings."""
    import numpy as np
    import pandas as pd

    frame = pd.read_parquet(HOLDOUT)
    probabilities = np.load(HOLDOUT_PROBS)["prob_mcdss"]
    order = frame["clinical_note"].str.len().sort_values(ascending=False, kind="stable").index[:limit]
    return [
        {
            "id": f"row-{i}",
            "note": str(frame["clinical_note"][i]),
            "probabilities": {c: float(p) for c, p in zip(CLASSES, probabilities[i])},
        }
        for i in order
    ]


def sentence_hits(note: str, span_start: int, span_end: int, sentences: List[List[str]]) -> List[List[str]]:
    """Labelled sentences that the span overlaps by at least three characters."""
    hits = []
    for sentence in sentences:
        start = note.find(sentence[0])
        if start == -1:
            raise ValueError(f"De-identification changed a labelled sentence: {sentence[0]!r}")
        if min(span_end, start + len(sentence[0])) - max(span_start, start) >= 3:
            hits.append(sentence)
    return hits


def score_vignette(state: DiagnosticGraphState, sentences: List[List[str]]) -> Dict[str, int]:
    score: Counter = Counter(
        {"correct": 0, "wrong": 0, "irrelevant": 0, "either": 0, "flag_right": 0, "flag_wrong": 0}
    )
    filed = set()
    for audit in state.claim_audits:
        if audit.get("category") == "red_flag" and audit["status"] == "verified":
            where = audit["spans"][0]
            for sentence in sentence_hits(state.clean_notes, where["start"], where["end"], sentences):
                score["flag_right" if "danger" in sentence[2:] else "flag_wrong"] += 1
    for span in state.grounded_spans:
        if span["category"] not in SIDE:  # a red flag, or a sentence left unclassified
            continue
        for sentence in sentence_hits(state.clean_notes, span["start_char"], span["end_char"], sentences):
            text, label = sentence[0], sentence[1]
            if label in ("h1", "h2"):
                score["correct" if SIDE[span["category"]] == label else "wrong"] += 1
                filed.add(text)
            else:
                score["irrelevant" if label == "neutral" else "either"] += 1
    score["findings"] = sum(s[1] in ("h1", "h2") for s in sentences)
    score["findings_used"] = len(filed)
    score["dangers"] = sum("danger" in s[2:] for s in sentences)
    return dict(score)


def run_case(graph: DiagnosticStateGraph, case: Dict[str, Any]) -> Dict[str, Any]:
    drafts: List[Dict[str, Any]] = []
    if graph.agent is not None:
        verify = type(graph.agent).verify

        def recording_verify(case_, output):
            analysis = verify(graph.agent, case_, output)
            drafts.append(
                {
                    "output": output.model_dump(),
                    "quotes": len(analysis.audits),
                    "rejected": analysis.rejected_count,
                    "not_in_note": sum(
                        a.get("reason") == "không có nguyên văn trong bệnh án" for a in analysis.audits
                    ),
                    "issues": analysis.issues,
                }
            )
            return analysis

        graph.agent.verify = recording_verify

    started = time.perf_counter()
    state = graph.invoke(
        DiagnosticGraphState(
            patient_id=case["id"],
            raw_clinical_notes=case["note"],
            calibrated_probabilities=case["probabilities"],
        )
    )
    record = {
        "id": case["id"],
        "h1": state.primary_diagnosis,
        "h2": state.differential_diagnosis,
        "mode": state.reasoning_mode,
        "llm_calls": state.llm_calls,
        "seconds": round(time.perf_counter() - started, 1),
        "warnings": state.warnings,
        "trace": [step["detail"] for step in state.trace],
        "reasoning": state.differential_reasoning,
        "reasoning_kept": bool(state.best and state.best.reasoning),
        "evidence": [
            {k: span.get(k) for k in ("category", "text", "reason")} for span in state.grounded_spans
        ],
        "investigations": state.recommended_investigations,
        "offsets_exact": all(
            state.clean_notes[s["start_char"] : s["end_char"]] == s["text"] for s in state.grounded_spans
        ),
        "drafts": drafts,
    }
    if "sentences" in case:
        record["split"] = case["split"]
        record["score"] = score_vignette(state, case["sentences"])
    return record


def ratio(part: float, whole: float) -> Optional[float]:
    return round(part / whole, 4) if whole else None


def summarize(records: List[Dict[str, Any]], template: bool) -> Dict[str, Any]:
    seconds = sorted(r["seconds"] for r in records)
    summary: Dict[str, Any] = {
        "cases": len(records),
        "median_seconds": round(statistics.median(seconds), 1),
        "max_seconds": seconds[-1],
        "all_offsets_exact": all(r["offsets_exact"] for r in records),
    }
    used = records
    if not template:
        used = [r for r in records if r["mode"] == "llm"]
        first = [r["drafts"][0] for r in records if r["drafts"]]
        quotes = sum(d["quotes"] for d in first)
        summary |= {
            "llm_answer_used": len(used),
            "llm_answer_used_rate": ratio(len(used), len(records)),
            "mean_llm_calls": round(statistics.mean(r["llm_calls"] for r in records), 2),
            "first_draft_quotes": quotes,
            "first_draft_quotes_not_in_note": sum(d["not_in_note"] for d in first),
            "first_draft_quotes_rejected": sum(d["rejected"] for d in first),
            "reasoning_kept_rate": ratio(sum(r["reasoning_kept"] for r in used), len(used)),
            "undecided_answers": sum(not r["evidence"] for r in used),
            "fallback_reasons": dict(
                Counter(w for r in records if r["mode"] != "llm" for w in r["warnings"])
            ),
        }
    scored = [r["score"] for r in used if "score" in r]
    if scored:
        total = Counter()
        for score in scored:
            total.update(score)
        summary |= {
            "filed_on_correct_side": total["correct"],
            "filed_on_wrong_side": total["wrong"],
            "side_accuracy": ratio(total["correct"], total["correct"] + total["wrong"]),
            "irrelevant_sentences_used": total["irrelevant"],
            "findings_used_rate": ratio(total["findings_used"], total["findings"]),
            "red_flags_right": total["flag_right"],
            "red_flags_wrong": total["flag_wrong"],
            "red_flag_sentences_in_reference": total["dangers"],
        }
    return summary


def build_section(name: str, records: List[Dict[str, Any]], template: bool) -> Dict[str, Any]:
    """Vignettes are summarized per split; only ``test`` was never used to adjust the agent."""
    if name != "vignettes":
        return {"summary": summarize(records, template)}
    splits = {split: [r for r in records if r["split"] == split] for split in ("test", "dev")}
    return {f"summary_{split}": summarize(part, template) for split, part in splits.items() if part}


def save_json(path: Path, content: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--base-url", default="http://localhost:11434/v1")
    parser.add_argument("--model", default="qwen3:4b-instruct")
    parser.add_argument("--template", action="store_true", help="score deterministic_template instead")
    parser.add_argument("--notes", type=int, default=0, help="also run on N real hold-out notes")
    parser.add_argument("--split", choices=("dev", "test"), default=None, help="only these vignettes")
    parser.add_argument("--budget-s", type=float, default=90.0, help="time budget per case")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--notes-output", type=Path, default=None, help="full answers on the real notes")
    args = parser.parse_args()
    if not args.template and not is_local_endpoint(args.base_url):
        parser.error("--base-url must be a local endpoint: hold-out notes stay on this network")

    logging.disable(logging.INFO)
    sys.stdout.reconfigure(encoding="utf-8")
    client = None if args.template else OpenAICompatibleClient(args.base_url, args.model)
    retriever = build_default_retriever()
    report: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "deterministic_template" if args.template else "llm",
        "model": None if args.template else args.model,
        "budget_s": args.budget_s,
        "embedding_mode": retriever.embedding_mode,
        "vignettes_sha256": hashlib.sha256(VIGNETTES.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "scope": (
            "Side accuracy on synthetic vignettes labelled by an AI, not by a clinician. "
            "Not a measure of clinical validity."
        ),
    }
    case_sets = {"vignettes": [c for c in load_vignettes() if args.split in (None, c["split"])]}
    if args.notes:  # the hold-out notes are not in git, the vignettes are
        case_sets["notes"] = load_notes(args.notes)
    for name, cases in case_sets.items():
        records = []
        for case in cases:
            graph = DiagnosticStateGraph(retriever=retriever, llm_client=client, llm_budget_s=args.budget_s)
            records.append(run_case(graph, case))
            last = records[-1]
            print(f"{case['id']:8} {last['mode']:22} {last['seconds']:6.1f}s {last.get('score', '')}", flush=True)
        report[name] = build_section(name, records, args.template)
        print(json.dumps(report[name], ensure_ascii=False, indent=2), flush=True)
        if name == "vignettes":
            report[name]["cases"] = records
        elif args.notes_output:
            save_json(args.notes_output, records)
    if args.output:
        save_json(args.output, report)


if __name__ == "__main__":
    main()

"""Evaluate Recall@K on the explicitly labelled Member 3 query set (supports live Qdrant Hybrid or BM25)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from src.agent.retriever import HybridGuidelineRetriever


def evaluate(
    queries: List[Dict[str, Any]],
    k: int = 3,
    qdrant_url: str | None = None,
    qdrant_path: str | None = None,
    require_qdrant: bool = False,
) -> Dict[str, Any]:
    resolved_url = qdrant_url or os.getenv("QDRANT_URL")
    qdrant_client = None
    qdrant_points = None
    qdrant_target = "disabled"
    if resolved_url:
        from qdrant_client import QdrantClient

        qdrant_client = QdrantClient(url=resolved_url, timeout=5)
        info = qdrant_client.get_collection("clinical_guidelines")
        qdrant_points = info.points_count
        qdrant_target = resolved_url
    elif qdrant_path:
        from qdrant_client import QdrantClient

        qdrant_client = QdrantClient(path=qdrant_path)
        info = qdrant_client.get_collection("clinical_guidelines")
        qdrant_points = info.points_count
        qdrant_target = f"local_embedded:{qdrant_path}"
    elif require_qdrant:
        raise RuntimeError("QDRANT_URL or --qdrant-path must be set when require_qdrant=True")

    retriever = HybridGuidelineRetriever(
        qdrant_client=qdrant_client,
        strict_qdrant=bool(qdrant_client is not None or require_qdrant),
    )
    if (
        qdrant_client is not None
        and retriever.embedding_mode == "hashed_fallback"
        and os.getenv("MCDSS_ALLOW_HASHED_DENSE") != "1"
    ):
        raise RuntimeError(
            "Qdrant evaluation needs the encoder used at ingest: set MCDSS_DENSE_MODEL "
            "(or MCDSS_ALLOW_HASHED_DENSE=1 for a hash-ingested collection)."
        )

    hits = 0
    dense_hits = 0
    modes_seen = set()
    for item in queries:
        returned = {result["chunk_id"] for result in retriever.retrieve(item["query"], top_k=k)}
        hits += bool(returned.intersection(item["relevant_chunk_ids"]))
        meta = retriever.last_retrieval_metadata
        modes_seen.add(meta.get("mode", "unknown"))
        if qdrant_client is not None and meta.get("dense_hit_count", 0) <= 0:
            raise RuntimeError(f"Qdrant returned 0 dense hits for query {item.get('query_id')}: {meta}")
        if meta.get("dense_hit_count", 0) > 0:
            dense_hits += 1

    recall = hits / len(queries) if queries else 0.0
    mode_label = ", ".join(sorted(modes_seen)) if modes_seen else "bm25_only"
    dense_encoder = (retriever.dense_encoder or "none_bm25_only") if qdrant_client is not None else "none_bm25_only"
    return {
        "recall_at_k": recall,
        "query_count": len(queries),
        "corpus_size": len(retriever.corpus),
        "mode": mode_label,
        "qdrant_url": qdrant_target,
        "qdrant_points_count": qdrant_points,
        "queries_with_qdrant_hits": dense_hits,
        "dense_encoder": dense_encoder,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate Member 3 guideline retrieval.")
    parser.add_argument("--qdrant-url", default=None, help="Live Qdrant HTTP URL (defaults to QDRANT_URL env).")
    parser.add_argument("--qdrant-path", default=None, help="Persistent local embedded Qdrant directory.")
    parser.add_argument("--require-qdrant", action="store_true", help="Fail if Qdrant is unset or returns 0 hits.")
    parser.add_argument("--k", type=int, default=3)
    args = parser.parse_args()

    path = Path(__file__).resolve().parents[1] / "data/retrieval_queries_member3.json"
    queries = json.loads(path.read_text(encoding="utf-8"))
    summary = evaluate(
        queries,
        k=args.k,
        qdrant_url=args.qdrant_url,
        qdrant_path=args.qdrant_path,
        require_qdrant=args.require_qdrant,
    )
    print(
        f"Recall@{args.k}: {summary['recall_at_k']:.3f} ({summary['query_count']} labelled queries) | "
        f"mode={summary['mode']} | corpus={summary['corpus_size']} | "
        f"qdrant={summary['qdrant_url']} | qdrant_points={summary['qdrant_points_count']} | "
        f"dense_queries={summary['queries_with_qdrant_hits']} | encoder={summary['dense_encoder']}"
    )

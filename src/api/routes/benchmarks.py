"""
Baseline Benchmarks API Endpoints
Multimodal EHR CDSS - Phase 1 / Backlog 03 (Task 3.2)

Every metric is the mean over seeds stored in results/registry.json, the same source the
paper tables use, so the UI and the report cannot drift apart.
"""

import json
from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/benchmarks")

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REGISTRY_PATH = PROJECT_ROOT / "results" / "registry.json"

CLASSES = ["ASTHMA", "COPD", "HEART_FAILURE", "PNEUMONIA"]

# response key -> (registry model key, display name, modality)
BASELINE_MODELS = {
    "baseline_1_classical_tabular": ("catboost", "CatBoost", "Structured Tabular Only"),
    "baseline_2_tabular_deep": (
        "ft_transformer",
        "FT-Transformer (Tabular DL)",
        "Structured Tabular Only",
    ),
    "baseline_3_text_only": (
        "bert_ft",
        "Bio_ClinicalBERT fine-tune",
        "Unstructured Clinical Notes Only",
    ),
}
ABLATION_MODELS = {
    "tabular_only": ("ft_transformer", "FT-Transformer (Tabular-only)", "Structured Tabular"),
    "text_only": ("bert_frozen", "Frozen Bio_ClinicalBERT (Text-only)", "Clinical notes"),
    "concat_fusion": ("concat_frozen", "Concat Late Fusion", "Tabular + text"),
    "cross_attention_fusion": (
        "xattn_frozen",
        "Cross-Attention Gated Fusion",
        "Tabular + text",
    ),
}


def _load_registry() -> Dict[str, Any]:
    try:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="results/registry.json not found. Run scripts/build_results_registry.py first.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=500, detail=f"Error reading results/registry.json: {exc}"
        ) from exc


def _rows(registry: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {row["model"]: row for row in registry["rq1_multiseed_comparison"]["models"]}


def _metrics(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "macro_auroc": row["auroc_mean"],
        "macro_auroc_sd": row["auroc_sd"],
        "macro_auprc": row["auprc_mean"],
        "macro_f1": row["f1_mean"],
        "accuracy": row["accuracy_mean"],
        "brier_score": row["brier_score_mean"],
        "ece": row["ece_mean"],
        "n_seeds": row["n_seeds"],
    }


@router.options("/baselines")
async def options_baselines():
    """Direct OPTIONS handler for benchmark baselines endpoint."""
    return {"status": "ok"}


@router.get("/baselines")
def get_baseline_benchmarks() -> Dict[str, Any]:
    """Test metrics of the three single-modality baselines (mean over seeds)."""
    registry = _load_registry()
    rows = _rows(registry)
    results = {
        key: {"model_type": name, "data_modality": modality, **_metrics(rows[model])}
        for key, (model, name, modality) in BASELINE_MODELS.items()
    }
    best = max(results.values(), key=lambda item: item["macro_auroc"])
    return {
        "benchmark_metadata": {
            "evaluation_date": registry["metadata"]["generated_at"],
            "test_samples": registry["rq1_multiseed_comparison"]["test_n"],
            "num_classes": len(CLASSES),
            "classes": CLASSES,
            "source": "results/registry.json",
        },
        "results": results,
        "summary_findings": {
            "highest_auroc_model": best["model_type"],
            "highest_macro_auroc": best["macro_auroc"],
            "clinical_blindspot": (
                "Mô hình bảng không đọc được bệnh sử, còn mô hình văn bản không dùng trực tiếp "
                "các chỉ số dạng bảng."
            ),
            "external_validity_warning": (
                "Dữ liệu bán tổng hợp, cần thẩm định trên dữ liệu bệnh viện độc lập."
            ),
        },
    }


@router.options("/ablation")
async def options_ablation():
    """Direct OPTIONS handler for ablation benchmarks endpoint."""
    return {"status": "ok"}


@router.get("/ablation")
def get_ablation_benchmarks() -> Dict[str, Any]:
    """Tabular-only, text-only, concat and cross-attention fusion (mean over seeds)."""
    registry = _load_registry()
    rows = _rows(registry)
    tabular_auroc = rows["ft_transformer"]["auroc_mean"]
    models = {
        key: {
            "id": key,
            "name": name,
            "modality": modality,
            **_metrics(rows[model]),
            "net_gain_auroc": round(rows[model]["auroc_mean"] - tabular_auroc, 4),
            "description": f"Trung bình {rows[model]['n_seeds']} seed trên tập kiểm thử.",
        }
        for key, (model, name, modality) in ABLATION_MODELS.items()
    }
    cross, tabular = models["cross_attention_fusion"], models["tabular_only"]
    return {
        "experiment_metadata": {
            "evaluation_date": registry["metadata"]["generated_at"],
            "test_samples": registry["rq1_multiseed_comparison"]["test_n"],
            "num_classes": len(CLASSES),
            "split_strategy": "Strict group split",
            "classes": CLASSES,
            "source": "results/registry.json",
        },
        "models": models,
        "key_findings": {
            "auroc_gain_over_tabular": cross["net_gain_auroc"],
            "ece_reduction": f"ECE: {tabular['ece']:.4f} → {cross['ece']:.4f}",
            "best_configuration": max(models.values(), key=lambda m: m["macro_auroc"])["name"],
            "conclusion": "Số liệu là trung bình nhiều seed, chỉ áp dụng cho tập kiểm thử hiện hành.",
        },
    }

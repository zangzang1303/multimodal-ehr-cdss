"""Lazy, checkpoint-backed research inference for the multimodal API."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import torch

from src.models.calibration import TemperatureScalingCalibrator
from src.models.multimodal_fusion import AblationModel


DEFAULT_CHECKPOINT = Path(__file__).resolve().parents[2] / "data/checkpoints/multimodal_best.pt"


@lru_cache(maxsize=1)
def load_multimodal_artifacts():
    """Load only local model assets; never silently instantiate random text weights."""
    from transformers import AutoModel, AutoTokenizer

    checkpoint_path = Path(os.getenv("MCDSS_CHECKPOINT", str(DEFAULT_CHECKPOINT)))
    if not checkpoint_path.is_file():
        raise FileNotFoundError(f"Multimodal checkpoint unavailable: {checkpoint_path}")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    config = checkpoint["model_config"]
    model = AblationModel(mode=checkpoint["model_mode"], **config)
    model.load_state_dict(checkpoint["model_state"], strict=True)
    model.eval()

    text_model = checkpoint["text_model"]
    tokenizer = AutoTokenizer.from_pretrained(text_model, local_files_only=True)
    backbone = AutoModel.from_pretrained(text_model, local_files_only=True).eval()
    calibrator = TemperatureScalingCalibrator(float(checkpoint["temperature"])).eval()
    return checkpoint, model, tokenizer, backbone, calibrator


# Same placeholder the frontend RQ4 "drop text" toggle sends, so the masked-text stream
# matches what a clinician sees when toggling the text modality off.
MISSING_TEXT_PLACEHOLDER = "Khuyết văn bản bệnh án lâm sàng (RQ4 Missing-Modality Demo)."


def _encode_tabular(preprocessing: dict, tabular_features: dict) -> tuple[torch.Tensor, torch.Tensor]:
    numerical = torch.tensor(
        [[
            (float(tabular_features[name]) - float(preprocessing["scaler_mean"][index]))
            / float(preprocessing["scaler_scale"][index])
            for index, name in enumerate(preprocessing["numerical_features"])
        ]],
        dtype=torch.float32,
    )
    categorical = torch.tensor(
        [[
            next(
                (index + 1 for index, value in enumerate(preprocessing["category_values"][name])
                 if str(tabular_features[name]) == str(value)),
                0,
            )
            for name in preprocessing["categorical_features"]
        ]],
        dtype=torch.long,
    )
    return numerical, categorical


def _neutral_tabular(preprocessing: dict) -> tuple[torch.Tensor, torch.Tensor]:
    """Training-mean numerics (z = 0) and the reserved missing category (index 0, zero embedding)."""
    numerical = torch.zeros((1, len(preprocessing["numerical_features"])), dtype=torch.float32)
    categorical = torch.zeros((1, len(preprocessing["categorical_features"])), dtype=torch.long)
    return numerical, categorical


def _encode_text(note: str) -> tuple[torch.Tensor, torch.Tensor]:
    checkpoint, _, tokenizer, backbone, _ = load_multimodal_artifacts()
    tokens = tokenizer(
        note,
        padding="max_length",
        truncation=True,
        max_length=int(checkpoint["max_length"]),
        return_tensors="pt",
    )
    with torch.inference_mode():
        hidden = backbone(
            input_ids=tokens["input_ids"], attention_mask=tokens["attention_mask"]
        ).last_hidden_state
    return hidden, tokens["attention_mask"]


@lru_cache(maxsize=1)
def _placeholder_text_encoding() -> tuple[torch.Tensor, torch.Tensor]:
    return _encode_text(MISSING_TEXT_PLACEHOLDER)


def _forward(numerical, categorical, hidden, attention_mask) -> list[float]:
    _, model, _, _, calibrator = load_multimodal_artifacts()
    with torch.inference_mode():
        logits = model(numerical, categorical, hidden, attention_mask)
        return calibrator.predict_proba(logits)[0].tolist()


def predict_checkpoint(tabular_features: dict, deidentified_note: str) -> tuple[dict, list[float]]:
    checkpoint, *_ = load_multimodal_artifacts()
    numerical, categorical = _encode_tabular(checkpoint["preprocessing"], tabular_features)
    hidden, mask = _encode_text(deidentified_note)
    return checkpoint, _forward(numerical, categorical, hidden, mask)


def predict_checkpoint_with_streams(
    tabular_features: dict, deidentified_note: str
) -> tuple[dict, list[float], dict[str, list[float]]]:
    """Fused probabilities plus masked-modality estimates from the same checkpoint.

    The cross-attention model has no per-modality heads, so each stream re-runs the fused
    model with the other modality neutralised: ``tabular`` replaces the note with the RQ4
    placeholder; ``text`` sets numerics to the training mean and categories to "missing".
    These are contribution estimates, not separately trained unimodal models.
    """
    checkpoint, *_ = load_multimodal_artifacts()
    preprocessing = checkpoint["preprocessing"]
    numerical, categorical = _encode_tabular(preprocessing, tabular_features)
    hidden, mask = _encode_text(deidentified_note)
    fused = _forward(numerical, categorical, hidden, mask)
    placeholder_hidden, placeholder_mask = _placeholder_text_encoding()
    neutral_num, neutral_cat = _neutral_tabular(preprocessing)
    streams = {
        "tabular": _forward(numerical, categorical, placeholder_hidden, placeholder_mask),
        "text": _forward(neutral_num, neutral_cat, hidden, mask),
    }
    return checkpoint, fused, streams

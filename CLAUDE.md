# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

M-CDSS: a research multimodal clinical decision support system that classifies 4 respiratory/cardiac conditions (ASTHMA, COPD, HEART_FAILURE, PNEUMONIA) from tabular EHR features + free-text clinical notes, then explains predictions with a guideline RAG agent. Stack: Python (PyTorch, transformers/Bio_ClinicalBERT, CatBoost, FastAPI, Qdrant) + Next.js 14 frontend. Much of the documentation (README, `docs/`, `tasks/`, code comments) is in Vietnamese.

The data is semi-synthetic. Project work is organized into phases/backlogs with per-member task files in `tasks/` (Member 1 = ML/modeling, Member 2 = data/privacy, Member 3 = full-stack/integration); code comments often reference these (e.g. "Backlog 05 - Nhiệm vụ 1.2").

## Commands

Backend (run from repo root; `pytest.ini` sets `pythonpath = .`, imports are `from src.…`):

```bash
pip install -r requirements.txt            # full dev/ML env (pinned)
pip install -r requirements-deploy.txt     # lightweight API-only env (no torch/transformers)
python -m spacy download en_core_web_sm    # for NER-based de-identification

uvicorn src.api.main:app --reload --port 8000   # API; Swagger at /docs, health at /health

pytest tests/ -q                                        # all tests
pytest tests/test_api_endpoints.py::test_name -v        # single test
pytest -m "not gpu and not slow"                        # skip GPU / HF-weights tests
```

CI (`.github/workflows/ci.yml`) installs CPU torch + `requirements-deploy.txt` and runs only:

```bash
flake8 src/agent/ src/api/ src/evaluation/ --count --select=E9,F63,F7,F82 --show-source --statistics
pytest tests/test_agent_rag.py tests/test_agent_llm.py tests/test_eval_agent_llm.py tests/test_triage_rules.py tests/test_evidence_rules.py tests/test_agent_explain_api.py tests/test_evidence_grounder.py tests/test_knowledge_ingest.py tests/test_api_endpoints.py tests/test_multimodal_model.py -m "not gpu and not slow" -v
```

Formatting: black/isort with line length 100 (`pyproject.toml`); flake8 config in `.flake8`.

Frontend (`frontend/`): `npm ci`, `npm run dev`, `npm run lint`, `npm run build`. Uses `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`).

Full stack: `docker compose up --build -d` (qdrant :6333, api :8000, frontend :3000). The default API image is lightweight, so `/api/v1/predict/multimodal` and `/predict/baseline` return 503; `MCDSS_INSTALL_ML=1 HF_CACHE_DIR=~/.cache/huggingface docker compose up --build -d` installs the ML runtime and mounts the HF cache read-only (offline mode). `bash scripts/smoke_test.sh` checks a running stack end to end; on the lightweight image add `--allow-lightweight-no-torch`. Compose variables, including the LLM ones, are documented in `.env.example`.

## Research reproduction pipeline (Phase 3)

Requires `emilyalsentzer/Bio_ClinicalBERT` in the local HF cache (models are loaded with `local_files_only=True`); a GPU is recommended.

```bash
python scripts/rebuild_canonical_dataset.py                    # raw -> data/processed_rebuilt_strict/ + leakage audit + manifest
python -m src.data_pipeline.manifest data/processed_rebuilt_strict   # SHA-256 check, must PASS
python scripts/run_research_experiments.py {rq1|temporal|rq2|rq3|cv} # writes per-model/per-seed .npz to data/predictions/
python scripts/build_results_registry.py      # -> results/registry.json (never trains)
python scripts/export_latex_tables.py         # -> docs/paper_latex/generated/*.tex
python scripts/export_cohort_table.py
python scripts/export_model_card.py           # -> MODEL_CARD.md
python scripts/export_baseline_artifacts.py   # baseline models served by /predict/baseline
python scripts/check_paper.py                 # paper lint without TeX: undefined macros/refs, missing bib keys, TODOs
```

Agent/system evaluations are separate from model training:

```bash
python scripts/eval_rag.py                    # retrieval + grounding -> results/rag_evaluation_report.json
python scripts/benchmark_latency.py [--base-url http://127.0.0.1:8000]   # in-process if --base-url is omitted
python scripts/eval_agent_llm.py --model qwen3:4b-instruct --base-url http://localhost:11434/v1   # --template scores the non-LLM mode
```

`eval_agent_llm.py --notes N` runs on real hold-out notes and its answers quote them, so `--notes-output` must point outside the repository.

Data governance rules that matter when editing code:
- **Single source of truth:** every reported number (paper, slides, UI, MODEL_CARD.md) is generated from `results/registry.json`, which is built from saved predictions in `data/predictions/` plus the saved RQ3, RAG and latency reports in `results/`. Never hand-type metrics into docs/tables; regenerate them through the scripts above.
- The canonical dataset is `data/processed_rebuilt_strict/` (train/val/test parquet), verified against `data/DATA_MANIFEST.json`. Training/eval scripts call `verify_manifest()` first. `data/processed/` and `data/processed_strict/` are legacy; `data/legacy_invalid_2026-11-19/` holds invalidated results.
- Parquet, `.pt`, `.jsonl`, `.csv` files and `data/raw/` are gitignored, so they may be missing locally (the checkpoint `data/checkpoints/multimodal_best.pt` is tracked, though).
- Experiments are pre-registered in `docs/11_ANALYSIS_PLAN.md` (frozen hash in `results/preregistration/`).
- Splits are patient/source-group aware; MICE imputation is fit on train only.

## Architecture

Request flow: Next.js UI (`frontend/src/lib/api.ts`) → FastAPI (`src/api/main.py`, all routers mounted under `/api/v1` via `src/api/routes/__init__.py`) → model services + agent.

- **`src/data_pipeline/`**: `deidentifier.py` (`ClinicalDeidentifier`, regex + optional spaCy/Presidio NER; also applied at inference time before any note is used), `temporal_aligner.py` (drops gold-standard/post-diagnosis tests to prevent label leakage), `imputer.py` (MICE), `dataset_loader.py`, `note_variants.py` (RQ2 note ablations), `manifest.py`.
- **`src/models/`**: `tabular_encoder.py` (FT-Transformer), `text_encoder.py` / `text_tail.py` / `backbone_loader.py` (ClinicalBERT), `multimodal_fusion.py` (`AblationModel` with modes such as cross-attention and concat fusion), `calibration.py` (temperature scaling), `baselines.py` (classical tabular baselines; `NUMERICAL_FEATURES`/`CATEGORICAL_FEATURES` define the feature contract), `checkpoint_io.py`.
- **`src/api/`**: `routes/inference.py` (`/predict/status`, `/predict/baseline`, `/predict/multimodal`, `/predict/mock`), `routes/agent_chat.py` (`/agent/explain`), `routes/benchmarks.py`, `routes/evaluation_routes.py` (`/evaluation/benchmark`, `/evaluation/registry`, served from saved result files). `multimodal_service.py` and `baseline_service.py` load artifacts lazily (`lru_cache`), and torch is imported lazily so the lightweight deploy image boots without ML dependencies. Missing artifacts mean 503, never random weights. Simulated output is opt-in only: `/predict/baseline` uses a heuristic only with `MCDSS_ALLOW_HEURISTIC_BASELINE=1`, and the UI calls `/predict/mock` only with `NEXT_PUBLIC_DEMO_MOCK=1`. The checkpoint path can be overridden with `MCDSS_CHECKPOINT`. `/predict/multimodal` also returns `modality_streams`: masked-modality estimates from the *same* cross-attention checkpoint (text → RQ4 placeholder note; tabular → train-mean numerics + missing-category index 0), not separately trained unimodal models. On startup `main.py` warms the checkpoint and retriever in a background thread (`MCDSS_WARMUP=0` disables; `tests/conftest.py` sets it, plus `MCDSS_DENSE_MODEL=none` and an empty `MCDSS_LLM_BASE_URL`). Request/response models are in `schemas.py`; the TS interfaces in `frontend/src/lib/api.ts` mirror them.
- **`src/agent/`**: `diagnostic_graph.py` is the only pipeline behind `/agent/explain`: triage/de-ID → hybrid guideline retrieval → reasoning → evidence grounding → safety audit. Reasoning has two modes. `deterministic_template` is the fallback: `evidence_rules.py` files each note sentence under H1 (`supporting`), H2 (`counter`) or neither (`neutral`) by fixed rules, and the UI labels them with the disease name. Tune those rules only on the `dev` cases of `data/agent_llm_vignettes.json`, never on `test`, and report side accuracy together with findings used. `llm` is the default (`llm_client.py`: local Ollama with `qwen3:4b-instruct` when `MCDSS_LLM_BASE_URL` is unset; `off` or empty disables it; a custom URL, any OpenAI-compatible server, also needs `MCDSS_LLM_MODEL`; non-private hosts are refused unless `MCDSS_LLM_ALLOW_REMOTE=1`). In `llm` mode `diagnostic_agent.py` verifies every quote, number and guideline id, the graph loops back to let the model fix rejected items or request more guideline text (max 3 calls, `MCDSS_LLM_TIMEOUT_S` in total), and any failure falls back to the template with a `warning`. The JSON keys the LLM sees (`ReasonerOutput` aliases) must stay in alphabetical order, because Ollama writes keys alphabetically. After changing the prompt, schema or verifier, rerun `scripts/eval_agent_llm.py`. `safety_auditor.py` red flags are rule-based and always run. `retriever.py` (`HybridGuidelineRetriever`) fuses BM25 with Qdrant dense search via RRF, and falls back to BM25-only on Qdrant errors unless `strict_qdrant=True`. The API gets it from `build_default_retriever()` (via `agent_chat.get_retriever()`): it loads the `rag_config.yaml` encoder (`all-mpnet-base-v2`, offline from the HF cache; `MCDSS_DENSE_MODEL` overrides, `none` → hashed vectors), connects to `QDRANT_URL` or an in-process `:memory:` Qdrant, and re-ingests the guideline corpus with that same encoder on every start. `/agent/explain` reports `retrieval_mode`/`embedding_mode`. `knowledge_ingest.py` (`get_qdrant_client`, which falls back to local storage at `data/vector_store/qdrant`) ingests the guideline corpus from `data/guidelines/*.json` (`CATALOG.yaml`). `evidence_grounder.py` maps claims back to `[start, end]` character spans in the **de-identified** note (`clean_notes`), not the raw input; `EvidenceViewer.tsx` relies on `note.slice(start, end) === text` and on spans not overlapping. `source_verified` is true only when the guideline JSON records it. Published RAG/latency numbers were measured in `deterministic_template` mode, before the rules in `evidence_rules.py` existed.
- **`src/evaluation/`**: metrics, statistics (bootstrap/CI tests), and decision-curve analysis used by the registry builder.
- **`configs/`**: `model_config.yaml` (plus a low-memory variant), `rag_config.yaml`, `data_schema.yaml`.
- **`docs/paper_latex/`**: the paper. `generated/` and `figures/generated/` are script outputs; don't edit them by hand.

Tests use a shared `client` fixture (`fastapi.testclient.TestClient(app)`) from `tests/conftest.py`. Mark tests that need CUDA with `@pytest.mark.gpu` and tests that need HF weights or heavy services with `@pytest.mark.slow`.

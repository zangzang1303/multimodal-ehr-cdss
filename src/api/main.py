"""
Main FastAPI Application Entrypoint
Multimodal Clinical Decision Support System (M-CDSS) - Phase 1
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
import logging
import os
import threading
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router as api_router

logger = logging.getLogger(__name__)


def _warm_up() -> None:
    """Pre-load the multimodal checkpoint and the guideline retriever (encoder + Qdrant ingest)
    so the first clinician request does not pay ~20 s of cold imports. Failures are logged only:
    lightweight images without torch still serve the other routes."""
    try:
        from src.api.multimodal_service import load_multimodal_artifacts

        load_multimodal_artifacts()
    except Exception as exc:
        logger.info("Multimodal warm-up skipped: %s", exc)
    try:
        from src.api.routes.agent_chat import get_retriever

        get_retriever()
    except Exception as exc:
        logger.warning("Retriever warm-up failed: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: warm models in the background so /health answers immediately.
    if os.getenv("MCDSS_WARMUP", "1") != "0":
        threading.Thread(target=_warm_up, name="mcdss-warmup", daemon=True).start()
    yield
    # Shutdown logic: cleanup


app = FastAPI(
    title="Multimodal EHR CDSS API",
    description="Multimodal Clinical Decision Support System - Phase 1: Baselines & Research Benchmark",
    version="1.0.0-phase1",
    lifespan=lifespan,
)

# CORS Configuration
default_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
configured_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
origins = [*default_origins, *configured_origins]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=(
        r"^(https?://(localhost|127\.0\.0\.1)(:\d+)?|"
        r"https://[a-z0-9-]+\.vercel\.app)$"
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include modular API routers
app.include_router(api_router, prefix="/api/v1")


@app.options("/health", tags=["System"])
async def health_options():
    """CORS / Direct OPTIONS handler for health endpoint."""
    return {"status": "ok"}


@app.get("/health", tags=["System"])
async def health_check():
    """
    System Health Check Endpoint
    Returns system status, version, and current UTC timestamp.
    """
    return {
        "status": "healthy",
        "version": "1.0.0-phase1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

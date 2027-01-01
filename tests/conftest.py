"""
Pytest Fixtures for Multimodal EHR CDSS Test Suite
"""

import os

# Keep the suite fast and offline: no background model warm-up, hashed guideline vectors.
os.environ.setdefault("MCDSS_WARMUP", "0")
os.environ.setdefault("MCDSS_DENSE_MODEL", "none")
# Never call an LLM configured in the developer's shell.
os.environ["MCDSS_LLM_BASE_URL"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from src.api.main import app


@pytest.fixture
def client():
    """
    TestClient fixture for FastAPI application testing.
    """
    with TestClient(app) as test_client:
        yield test_client

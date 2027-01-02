"""
Client for the LLM behind the differential reasoner.

Talks to any OpenAI-compatible ``/chat/completions`` endpoint (Ollama, vLLM, LM Studio,
``transformers serve``...). The project promises that clinical notes never leave the hospital
network, so endpoints outside localhost / private networks are refused unless the operator sets
``MCDSS_LLM_ALLOW_REMOTE=1``.

Environment:
    MCDSS_LLM_BASE_URL      unset = http://127.0.0.1:11434/v1 (local Ollama); "off" or empty = LLM mode off
    MCDSS_LLM_MODEL         model name as the server knows it; only the default server has a default model
    MCDSS_LLM_API_KEY       optional bearer token
    MCDSS_LLM_ALLOW_REMOTE  "1" allows a public endpoint
    MCDSS_LLM_TIMEOUT_S     time budget for all LLM calls of one request (default 90)
"""

from __future__ import annotations

import ipaddress
import json
import os
import re
from functools import lru_cache
from typing import Any, Dict, List, Optional, Protocol
from urllib.parse import urlsplit

import httpx

_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_CONNECT_TIMEOUT_S = 3.0
DEFAULT_BASE_URL = "http://127.0.0.1:11434/v1"  # not "localhost": Windows would try IPv6 first and lose 2 s
DEFAULT_MODEL = "qwen3:4b-instruct"


class LLMError(RuntimeError):
    """The LLM is misconfigured, unreachable, or did not answer with a JSON object."""


class LLMOutputError(LLMError):
    """The LLM answered, but not with a usable JSON object; asking again may help."""


class LLMClient(Protocol):
    model: str

    def generate_json(
        self, messages: List[Dict[str, str]], schema: Dict[str, Any], timeout_s: float
    ) -> Dict[str, Any]: ...


def is_local_endpoint(url: str) -> bool:
    """True for loopback, private addresses and names that only resolve inside a private network."""
    host = (urlsplit(url).hostname or "").lower()
    if not host:
        return False
    try:
        address = ipaddress.ip_address(host)
        return address.is_loopback or address.is_private
    except ValueError:
        # A name without dots is localhost or a Docker service name.
        return "." not in host or host.endswith((".local", ".internal", ".lan"))


def parse_json_object(text: str) -> Dict[str, Any]:
    """Extract the first JSON object from a completion (tolerates <think> blocks and code fences)."""
    cleaned = _THINK_BLOCK.sub("", text or "")
    start = cleaned.find("{")
    if start == -1:
        raise LLMOutputError("LLM không trả về JSON")
    try:
        value, _ = json.JSONDecoder().raw_decode(cleaned[start:])
    except json.JSONDecodeError as exc:
        raise LLMOutputError(f"LLM trả về JSON hỏng ({exc.msg})") from exc
    return value


class OpenAICompatibleClient:
    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str = "",
        max_tokens: int = 1200,
        transport: Optional[httpx.BaseTransport] = None,
    ):
        self.model = model
        self.max_tokens = max_tokens
        self._url = base_url.rstrip("/") + "/chat/completions"
        self._http = httpx.Client(
            headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
            transport=transport,
        )

    def _post(self, payload: Dict[str, Any], timeout_s: float) -> httpx.Response:
        try:
            return self._http.post(
                self._url,
                json=payload,
                timeout=httpx.Timeout(timeout_s, connect=min(_CONNECT_TIMEOUT_S, timeout_s)),
            )
        except httpx.TimeoutException as exc:
            raise LLMError(f"LLM không trả lời trong {timeout_s:.0f} giây") from exc
        except httpx.HTTPError as exc:
            raise LLMError(f"không kết nối được máy chủ LLM ({type(exc).__name__})") from exc

    def generate_json(
        self, messages: List[Dict[str, str]], schema: Dict[str, Any], timeout_s: float
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": self.max_tokens,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "differential_analysis", "schema": schema},
            },
        }
        response = self._post(payload, timeout_s)
        if response.status_code in (400, 422):
            # Server without structured-output support: the prompt still asks for JSON.
            payload.pop("response_format")
            response = self._post(payload, timeout_s)
        if response.status_code != 200:
            raise LLMError(f"máy chủ LLM trả về HTTP {response.status_code}")
        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMError("phản hồi của máy chủ LLM sai định dạng") from exc
        return parse_json_object(content)


@lru_cache(maxsize=4)
def _build_client(base_url: str, model: str, api_key: str) -> OpenAICompatibleClient:
    return OpenAICompatibleClient(base_url, model, api_key)


def load_llm_client() -> Optional[LLMClient]:
    """Client described by the environment (default: a local Ollama), or None when LLM mode is off.

    The server is not contacted here; if it is down, each request falls back to the template.
    Raises LLMError when it is configured but must not be used.
    """
    configured_url = os.getenv("MCDSS_LLM_BASE_URL")
    base_url = DEFAULT_BASE_URL if configured_url is None else configured_url.strip()
    # PowerShell deletes a variable that is set to "", hence the explicit word.
    if base_url.lower() in ("", "off"):
        return None
    model = os.getenv("MCDSS_LLM_MODEL", "").strip()
    if not model and configured_url is None:
        model = DEFAULT_MODEL
    if not model:
        raise LLMError("thiếu MCDSS_LLM_MODEL")
    if not is_local_endpoint(base_url) and os.getenv("MCDSS_LLM_ALLOW_REMOTE") != "1":
        raise LLMError(
            "MCDSS_LLM_BASE_URL trỏ ra ngoài mạng nội bộ; đặt MCDSS_LLM_ALLOW_REMOTE=1 nếu chấp nhận "
            "gửi ghi chú đã khử định danh ra ngoài"
        )
    return _build_client(base_url, model, os.getenv("MCDSS_LLM_API_KEY", "").strip())


def llm_time_budget_s() -> float:
    return float(os.getenv("MCDSS_LLM_TIMEOUT_S", "").strip() or 90)

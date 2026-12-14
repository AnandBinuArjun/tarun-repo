"""Loopback-only Ollama runtime provider with health checks, error taxonomy, and timing."""

from __future__ import annotations

import json
import time
from typing import Any
from urllib.parse import urlparse

import httpx

from aipt.models.base import LLMHealthStatus

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"


class OllamaProviderError(RuntimeError):
    """Classified error from local Ollama inference."""

    def __init__(self, category: str, message: str, elapsed_seconds: float = 0.0) -> None:
        super().__init__(f"{category}: {message}")
        self.category = category
        self.elapsed_seconds = elapsed_seconds


def _assert_loopback_ollama_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError(f"Ollama endpoint must be loopback-only (got {url!r})")
    return url.rstrip("/")


class OllamaProvider:
    """Shared local Ollama HTTP client supporting sequential load/unload and telemetry."""

    def __init__(
        self,
        base_url: str = DEFAULT_OLLAMA_URL,
        *,
        timeout_seconds: float = 300.0,
        temperature: float = 0.0,
        context_length: int = 4096,
        max_output_tokens: int = 1024,
        top_p: float = 0.9,
    ) -> None:
        self.base_url = _assert_loopback_ollama_url(base_url)
        self.timeout_seconds = timeout_seconds
        self.temperature = temperature
        self.context_length = context_length
        self.max_output_tokens = max_output_tokens
        self.top_p = top_p

    def health_check(self, model_id: str, model_name: str) -> LLMHealthStatus:
        try:
            with httpx.Client(timeout=5.0, trust_env=False, follow_redirects=False) as client:
                ver_resp = client.get(f"{self.base_url}/api/version")
                runtime_ver = ver_resp.json().get("version") if ver_resp.status_code == 200 else None
                tags_resp = client.get(f"{self.base_url}/api/tags")
                if tags_resp.status_code != 200:
                    return LLMHealthStatus(
                        model_id=model_id,
                        model_name=model_name,
                        reachable=True,
                        installed=False,
                        runtime_version=runtime_ver,
                        error=f"tags_http_{tags_resp.status_code}",
                    )
                models = tags_resp.json().get("models", [])
                match = next((m for m in models if m.get("name") == model_name or m.get("model") == model_name), None)
                return LLMHealthStatus(
                    model_id=model_id,
                    model_name=model_name,
                    reachable=True,
                    installed=match is not None,
                    digest=match.get("digest") if match else None,
                    runtime_version=runtime_ver,
                    error=None if match else f"model_not_installed:{model_name}",
                )
        except Exception as exc:
            return LLMHealthStatus(
                model_id=model_id,
                model_name=model_name,
                reachable=False,
                installed=False,
                error=f"service_unavailable: {exc}",
            )

    def generate(
        self,
        model_name: str,
        prompt: str,
        *,
        seed: int | None = None,
        retries: int = 1,
    ) -> dict[str, Any]:
        options: dict[str, Any] = {
            "temperature": self.temperature,
            "num_ctx": self.context_length,
            "num_predict": self.max_output_tokens,
            "top_p": self.top_p,
        }
        if seed is not None:
            options["seed"] = seed

        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }
        last_exc: Exception | None = None
        for _ in range(max(1, retries + 1)):
            t0 = time.perf_counter_ns()
            try:
                with httpx.Client(timeout=self.timeout_seconds, trust_env=False, follow_redirects=False) as client:
                    resp = client.post(f"{self.base_url}/api/generate", json=payload)
                elapsed_s = (time.perf_counter_ns() - t0) / 1e9
                if resp.status_code != 200:
                    raise OllamaProviderError("http_error", f"status={resp.status_code}", elapsed_s)
                data = resp.json()
                data["client_elapsed_seconds"] = round(elapsed_s, 6)
                data["requested_options"] = options
                return data
            except httpx.TimeoutException as exc:
                elapsed_s = (time.perf_counter_ns() - t0) / 1e9
                last_exc = OllamaProviderError("timeout", str(exc), elapsed_s)
            except OllamaProviderError:
                raise
            except (httpx.ConnectError, OSError) as exc:
                elapsed_s = (time.perf_counter_ns() - t0) / 1e9
                last_exc = OllamaProviderError("service_unavailable", str(exc), elapsed_s)
            except json.JSONDecodeError as exc:
                elapsed_s = (time.perf_counter_ns() - t0) / 1e9
                last_exc = OllamaProviderError("invalid_json", str(exc), elapsed_s)
        assert last_exc is not None
        raise last_exc

    def unload(self, model_name: str) -> bool:
        try:
            with httpx.Client(timeout=10.0, trust_env=False, follow_redirects=False) as client:
                resp = client.post(f"{self.base_url}/api/generate", json={"model": model_name, "keep_alive": 0, "stream": False})
                return resp.status_code == 200
        except Exception:
            return False

"""VulnReason-Llama adapter (llama3.1:8b via local Ollama)."""

from __future__ import annotations

from aipt.models.qwen import _OllamaLLMAdapterBase


class VulnReasonLlamaAdapter(_OllamaLLMAdapterBase):
    model_id = "vulnreason_llama"
    display_name = "Llama 3.1 8B"
    model_name = "llama3.1:8b"

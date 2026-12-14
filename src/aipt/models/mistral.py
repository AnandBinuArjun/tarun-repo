"""VulnReason-Mistral adapter (mistral:7b via local Ollama)."""

from __future__ import annotations

from aipt.models.qwen import _OllamaLLMAdapterBase


class VulnReasonMistralAdapter(_OllamaLLMAdapterBase):
    model_id = "vulnreason_mistral"
    display_name = "Mistral 7B"
    model_name = "mistral:7b"

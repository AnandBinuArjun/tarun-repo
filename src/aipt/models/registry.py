"""Central LLM-only model registry (Qwen 2.5 7B, Llama 3.1 8B, Mistral 7B)."""

from __future__ import annotations

from typing import Type

from aipt.models.base import BaseLLMAdapter
from aipt.models.llama import VulnReasonLlamaAdapter
from aipt.models.mistral import VulnReasonMistralAdapter
from aipt.models.ollama_provider import OllamaProvider
from aipt.models.qwen import VulnReasonQwenAdapter

MODEL_REGISTRY: dict[str, Type[BaseLLMAdapter]] = {
    "vulnreason_qwen": VulnReasonQwenAdapter,
    "vulnreason_llama": VulnReasonLlamaAdapter,
    "vulnreason_mistral": VulnReasonMistralAdapter,
}


def list_models() -> list[dict[str, str]]:
    return [
        {"model_id": cls.model_id, "display_name": cls.display_name, "model_name": cls.model_name, "provider": "ollama"}
        for cls in MODEL_REGISTRY.values()
    ]


def get_model_adapter(model_id: str, provider: OllamaProvider | None = None) -> BaseLLMAdapter:
    if model_id not in MODEL_REGISTRY:
        raise KeyError(f"Unknown LLM model_id {model_id!r}. Allowed: {sorted(MODEL_REGISTRY)}")
    return MODEL_REGISTRY[model_id](provider=provider)

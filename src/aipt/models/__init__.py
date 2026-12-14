"""LLM-only model layer for AIPT-RF (Qwen 2.5 7B, Llama 3.1 8B, Mistral 7B)."""

from aipt.models.base import BaseLLMAdapter, LLMFinding, LLMHealthStatus
from aipt.models.llama import VulnReasonLlamaAdapter
from aipt.models.mistral import VulnReasonMistralAdapter
from aipt.models.ollama_provider import OllamaProvider
from aipt.models.qwen import VulnReasonQwenAdapter
from aipt.models.registry import MODEL_REGISTRY, get_model_adapter, list_models

__all__ = [
    "BaseLLMAdapter",
    "LLMFinding",
    "LLMHealthStatus",
    "OllamaProvider",
    "VulnReasonQwenAdapter",
    "VulnReasonLlamaAdapter",
    "VulnReasonMistralAdapter",
    "MODEL_REGISTRY",
    "get_model_adapter",
    "list_models",
]

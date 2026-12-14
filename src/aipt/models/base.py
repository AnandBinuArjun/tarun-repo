"""Standardised LLM adapter interface and structured finding contract (Phase 09)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Literal

from pydantic import BaseModel, Field

from aipt.schemas import Observation


class LLMHealthStatus(BaseModel):
    model_id: str
    model_name: str
    provider: str = "ollama"
    reachable: bool
    installed: bool
    digest: str | None = None
    runtime_version: str | None = None
    error: str | None = None


class LLMFinding(BaseModel):
    finding_id: str
    model_id: str
    target_alias: str = "bloghub-lab-01"
    snapshot_id: str
    component: str
    location: str
    cwe_id: str = Field(pattern=r"^CWE-\d+$")
    severity: Literal["critical", "high", "medium", "low", "info", "unknown"]
    description: str
    evidence_ids: list[str] = Field(default_factory=list)
    retrieval_citations: list[str] = Field(default_factory=list)
    evidence_justification: str
    abstained: bool = False
    verification_status: Literal["pending", "supported", "inconclusive", "rejected"] = "pending"


class BaseLLMAdapter(ABC):
    """Common interface for independent local LLM adapters (no local training)."""

    model_id: str
    display_name: str
    model_name: str

    @abstractmethod
    def initialise(self) -> None: ...

    @abstractmethod
    def health_check(self) -> LLMHealthStatus: ...

    @abstractmethod
    def predict(
        self,
        observations: list[Observation],
        *,
        rag_enabled: bool = True,
        seed: int | None = None,
        retrieved_context: dict[str, list[dict[str, Any]]] | None = None,
    ) -> dict[str, Any]: ...

    @abstractmethod
    def validate_output(self, raw_response: str, valid_evidence_ids: set[str], valid_citations: set[str]) -> tuple[bool, list[str]]: ...

    @abstractmethod
    def get_metadata(self) -> dict[str, Any]: ...

    @abstractmethod
    def get_resource_usage(self) -> dict[str, Any]: ...

    @abstractmethod
    def unload(self) -> bool: ...

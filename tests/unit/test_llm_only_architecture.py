"""Unit tests for the LLM-only architecture (Qwen 2.5, Llama 3.1, Mistral + Deterministic Verification)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from aipt.experiments.llm_runner import run_llm_only_experiment
from aipt.ingest import import_observations
from aipt.models.base import LLMFinding
from aipt.models.ollama_provider import OllamaProvider, OllamaProviderError
from aipt.models.registry import MODEL_REGISTRY, get_model_adapter, list_models
from aipt.verification.engine import DeterministicVerificationEngine

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_models_yaml_and_registry_are_llm_only() -> None:
    cfg = yaml.safe_load(Path("configs/models.yaml").read_text(encoding="utf-8"))
    assert set(cfg["models"].keys()) == {"vulnreason_qwen", "vulnreason_llama", "vulnreason_mistral"}
    assert cfg["models"]["vulnreason_qwen"]["model"] == "qwen2.5:7b"
    assert cfg["models"]["vulnreason_llama"]["model"] == "llama3.1:8b"
    assert cfg["models"]["vulnreason_mistral"]["model"] == "mistral:7b"
    assert cfg["experiment"]["seeds"] == [42, 101, 202, 303, 404]

    assert set(MODEL_REGISTRY.keys()) == {"vulnreason_qwen", "vulnreason_llama", "vulnreason_mistral"}
    assert "vuln_forest" not in MODEL_REGISTRY
    assert "vuln_neural" not in MODEL_REGISTRY
    assert len(list_models()) == 3


def test_ollama_provider_rejects_external_urls() -> None:
    with pytest.raises(ValueError, match="loopback-only"):
        OllamaProvider(base_url="http://example.com:11434")


def test_deterministic_verification_engine_outcomes() -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted[:1]
    obs_id = str(obs[0].observation_id)
    engine = DeterministicVerificationEngine(expected_target=obs[0].target_alias)

    findings = [
        LLMFinding(
            finding_id="f-sup",
            model_id="vulnreason_qwen",
            target_alias=obs[0].target_alias,
            snapshot_id=obs[0].snapshot_id,
            component="auth",
            location="/login",
            cwe_id="CWE-89",
            severity="high",
            description="SQLi indicator check",
            evidence_ids=[obs_id],
            evidence_justification="Matches evidence",
        ),
        LLMFinding(
            finding_id="f-dup",
            model_id="vulnreason_qwen",
            target_alias=obs[0].target_alias,
            snapshot_id=obs[0].snapshot_id,
            component="auth",
            location="/login",
            cwe_id="CWE-89",
            severity="high",
            description="Duplicate finding",
            evidence_ids=[obs_id],
            evidence_justification="Duplicate",
        ),
        LLMFinding(
            finding_id="f-bad-ev",
            model_id="vulnreason_llama",
            target_alias=obs[0].target_alias,
            snapshot_id=obs[0].snapshot_id,
            component="posts",
            location="/post/1",
            cwe_id="CWE-79",
            severity="medium",
            description="Missing evidence ref",
            evidence_ids=["nonexistent-obs-id"],
            evidence_justification="Invalid ref",
        ),
        LLMFinding(
            finding_id="f-abstain",
            model_id="vulnreason_mistral",
            target_alias=obs[0].target_alias,
            snapshot_id=obs[0].snapshot_id,
            component="core",
            location="/",
            cwe_id="CWE-200",
            severity="info",
            description="Insufficient evidence",
            evidence_ids=[obs_id],
            evidence_justification="Abstained",
            abstained=True,
        ),
    ]
    res = engine.verify_batch(findings, obs)
    assert res["rule_version"] == "1.0.0"
    assert res["counts"]["rejected"] == 2
    assert res["counts"]["supported"] + res["counts"]["inconclusive"] == 2


def test_llm_runner_32_planned_runs_and_blocked_honesty(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted[:2]

    class UnavailableProvider(OllamaProvider):
        def health_check(self, model_id: str, model_name: str):
            from aipt.models.base import LLMHealthStatus

            return LLMHealthStatus(
                model_id=model_id,
                model_name=model_name,
                reachable=False,
                installed=False,
                error="service_unavailable: ollama not installed",
            )

        def generate(self, model_name: str, prompt: str, *, seed=None, retries: int = 1):
            raise OllamaProviderError("service_unavailable", "ollama not installed", 0.01)

        def unload(self, model_name: str) -> bool:
            return False

    manifest = run_llm_only_experiment(
        obs,
        tmp_path / "llm_out",
        provider=UnavailableProvider(),
    )
    assert manifest["architecture"] == "LLM_ONLY"
    assert manifest["planned_runs"] == 32
    assert len(manifest["llm_runs"]) == 30
    assert all(r["status"] == "blocked_ollama_unavailable" for r in manifest["llm_runs"])
    assert all(r["inference_seconds"] is None for r in manifest["llm_runs"])
    assert manifest["deterministic_baseline"]["status"] == "completed"
    assert manifest["manual_baseline"]["status"] == "pending_human_assessment"
    assert (tmp_path / "llm_out" / "llm_experiment_manifest.json").exists()


def test_llm_adapter_validates_structured_json() -> None:
    adapter = get_model_adapter("vulnreason_qwen")
    ok, errs = adapter.validate_output(
        json.dumps(
            {
                "cwe_id": "CWE-89",
                "evidence_ids": ["obs-1"],
                "retrieval_citations": ["cwe-89-doc"],
                "abstained": False,
            }
        ),
        {"obs-1"},
        {"cwe-89-doc"},
    )
    assert ok is True
    assert errs == []

    bad_ok, bad_errs = adapter.validate_output("{not-json", {"obs-1"}, set())
    assert bad_ok is False
    assert any("invalid_json" in e for e in bad_errs)

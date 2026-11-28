"""Unit tests for Phase 5 VulnReason FAISS retrieval, citation validation, and abstention."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest

from aipt.inference import OllamaLocalTransport, predict_vuln_reason
from aipt.ingest import import_observations
from aipt.rag import CorpusIsolationError, build_faiss_index, retrieve_top_k

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"
CORPUS_FILE = FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"


class StubLocalTransport:
    """Deterministic local transport stub for testing JSON schema & citation validation."""

    def __init__(self, mode: str = "valid") -> None:
        self.mode = mode

    def generate(self, prompt: str) -> dict:
        if self.mode == "invalid_json":
            return {"response": "not-json{{{", "prompt_eval_count": 10, "eval_count": 5}
        if self.mode == "hallucinated_doc":
            obs_id = prompt.split("observation_id: ")[1].splitlines()[0].strip()
            return {
                "response": json.dumps(
                    {
                        "abstained": False,
                        "insufficient_evidence_reason": None,
                        "findings": [
                            {
                                "component": "sqli",
                                "location": "/low.php",
                                "cwe": "CWE-89",
                                "severity": "high",
                                "evidence_ids": [obs_id],
                                "retrieved_doc_ids": ["FAKE-DOC-999"],
                                "rationale": "Hallucinated doc reference.",
                            }
                        ],
                    }
                ),
                "prompt_eval_count": 20,
                "eval_count": 15,
            }
        if self.mode == "abstain":
            return {
                "response": json.dumps(
                    {
                        "abstained": True,
                        "insufficient_evidence_reason": "Truncated log lacks root cause.",
                        "findings": [],
                    }
                ),
                "prompt_eval_count": 12,
                "eval_count": 8,
            }

        obs_id = prompt.split("observation_id: ")[1].splitlines()[0].strip()
        return {
            "response": json.dumps(
                {
                    "abstained": False,
                    "insufficient_evidence_reason": None,
                    "findings": [
                        {
                            "component": "sqli_module",
                            "location": "/low.php",
                            "cwe": "CWE-89",
                            "severity": "high",
                            "evidence_ids": [obs_id],
                            "retrieved_doc_ids": ["CWE-89-DEF-001"],
                            "rationale": "Evidence shows unparameterized SQL query.",
                        }
                    ],
                }
            ),
            "prompt_eval_count": 30,
            "eval_count": 25,
        }


def test_faiss_index_build_retrieve_and_isolation(tmp_path: Path) -> None:
    with pytest.raises(CorpusIsolationError):
        build_faiss_index([FIXTURES_DIR / "synthetic_ground_truth.json"], tmp_path / "bad_idx")

    idx_dir = tmp_path / "faiss_idx"
    manifest = build_faiss_index([CORPUS_FILE], idx_dir)
    assert manifest.document_count == 4
    assert manifest.chunk_count >= 4

    hits = retrieve_top_k("SQL injection prepared statement", idx_dir, top_k=2)
    assert len(hits) == 2
    assert any(h["doc_id"] == "CWE-89-DEF-001" for h in hits)


def test_vuln_reason_citation_validation_and_abstention(tmp_path: Path) -> None:
    idx_dir = tmp_path / "faiss_idx"
    build_faiss_index([CORPUS_FILE], idx_dir)
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted[:1]
    exp_id = uuid4()

    # Valid citation
    run, raw, findings, stats = predict_vuln_reason(
        obs, exp_id, index_dir=idx_dir, transport=StubLocalTransport("valid"), top_k=4
    )
    assert len(findings) == 1
    assert findings[0].confidence is None
    assert stats.invalid_schema_count == 0
    assert stats.hallucinated_doc_id_count == 0

    # Hallucinated doc_id rejected
    _, _, findings_hal, stats_hal = predict_vuln_reason(
        obs, exp_id, index_dir=idx_dir, transport=StubLocalTransport("hallucinated_doc"), top_k=4
    )
    assert len(findings_hal) == 0
    assert stats_hal.hallucinated_doc_id_count == 1

    # Invalid JSON counted
    _, _, findings_inv, stats_inv = predict_vuln_reason(
        obs, exp_id, index_dir=idx_dir, transport=StubLocalTransport("invalid_json"), top_k=4
    )
    assert len(findings_inv) == 0
    assert stats_inv.invalid_schema_count == 1

    # Abstention
    _, _, findings_abs, stats_abs = predict_vuln_reason(
        obs, exp_id, index_dir=idx_dir, transport=StubLocalTransport("abstain"), top_k=4
    )
    assert len(findings_abs) == 0
    assert stats_abs.invalid_schema_count == 0


def test_external_ollama_url_blocked() -> None:
    with pytest.raises(ValueError, match="External LLM endpoint blocked"):
        OllamaLocalTransport(base_url="https://api.example.com")


def test_vuln_reason_retrieval_off_ablation_and_runtime_settings(tmp_path: Path) -> None:
    idx_dir = tmp_path / "faiss_idx"
    build_faiss_index([CORPUS_FILE], idx_dir)
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted[:1]

    # With retrieval_off=True, any retrieved_doc_ids cited are flagged as hallucinated
    _, raw, findings, stats = predict_vuln_reason(
        obs,
        uuid4(),
        index_dir=idx_dir,
        transport=StubLocalTransport("valid"),
        retrieval_off=True,
    )
    assert len(findings) == 0
    assert stats.hallucinated_doc_id_count == 1
    assert raw[0].payload["retrieval_off"] is True
    assert stats.runtime_settings is not None
    assert stats.runtime_settings["top_k"] == 0
    assert "pretrained_contamination_risk" in stats.runtime_settings

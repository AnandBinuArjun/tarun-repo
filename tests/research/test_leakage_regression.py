"""Regression tests for Phase 04-12 leakage prevention, LLM error taxonomy, and execution modes."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

from aipt.adapters import parse_zap_json
from aipt.benchmark import run_repeated_benchmark
from aipt.experiment_runner import execute_bloghub_workflow
from aipt.inference import predict_vuln_reason
from aipt.ingest import import_ground_truth, import_labels, import_observations
from aipt.resource_monitor import monitor_resources
from aipt.schemas import SplitManifest, SplitName
from aipt.split import create_grouped_split

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_benchmark_fails_when_test_partition_is_empty(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    gt = import_ground_truth(FIXTURES_DIR / "synthetic_ground_truth.json")

    bad_split = SplitManifest(
        manifest_hash="c" * 64,
        seed=42,
        train_groups=["fam-dvwa"],
        validation_groups=["fam-api"],
        test_groups=["fam-missing"],
        observation_splits={str(o.observation_id): SplitName.TRAIN for o in obs},
        is_synthetic=True,
    )
    with pytest.raises(ValueError, match="Held-out test partition is empty"):
        run_repeated_benchmark(
            obs,
            labels,
            bad_split,
            gt,
            [FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"],
            tmp_path / "res",
            seeds=[42],
            models=["vuln_forest"],
        )


def test_zap_adapter_does_not_leak_alert_names(tmp_path: Path) -> None:
    zap_json = tmp_path / "zap.json"
    zap_json.write_text(
        json.dumps({"site": [{"alerts": [{"name": "SQL Injection CWE-89", "instances": [{"uri": "/search", "method": "GET", "param": "q", "evidence": "err"}]}]}]}),
        encoding="utf-8",
    )
    obs = parse_zap_json(zap_json, target_alias="bloghub-lab-01", snapshot_id="s1", family_id="f1")
    assert obs[0].structured_features["component"] == "http_endpoint"


def test_vuln_reason_error_taxonomy() -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted[:1]

    class TimeoutTransport:
        def generate(self, prompt: str) -> dict:
            raise httpx.ReadTimeout("timed out")

    _, _, _, stats_to = predict_vuln_reason(obs, uuid4(), transport=TimeoutTransport(), retrieval_off=True)
    assert stats_to.error_taxonomy["timeout"] == 1

    class BadJsonTransport:
        def generate(self, prompt: str) -> dict:
            return {"response": "{bad"}

    _, _, _, stats_js = predict_vuln_reason(obs, uuid4(), transport=BadJsonTransport(), retrieval_off=True)
    assert stats_js.error_taxonomy["invalid_json"] == 1


def test_real_bloghub_mode_rejects_synthetic_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import aipt.experiment_runner as er
    from aipt.schemas import EvidenceType, Observation

    monkeypatch.setattr(
        er,
        "prepare_lab_manifests",
        lambda *_a, **_kw: {"lab_manifest": {"runtime_containment_verified": True, "containment_ok": True}},
    )

    txt = "BlogHub synthetic test observation."
    obs_file = tmp_path / "bh_syn.json"
    obs_file.write_text(
        json.dumps(
            {
                "observations": [
                    {
                        "target_alias": "bloghub-lab-01",
                        "snapshot_id": "s1",
                        "family_id": "f1",
                        "evidence_type": "http_response",
                        "sanitised_text": txt,
                        "structured_features": {},
                        "source": "export",
                        "sha256": Observation.compute_content_sha256(
                            "bloghub-lab-01", "s1", "f1", EvidenceType.HTTP_RESPONSE, txt, {}, "export"
                        ),
                        "is_synthetic": True,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="refuses synthetic observations"):
        execute_bloghub_workflow(
            obs_file,
            FIXTURES_DIR / "synthetic_labels.json",
            FIXTURES_DIR / "synthetic_ground_truth.json",
            [FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"],
            tmp_path / "res",
            seeds=[42],
            mode="real_bloghub",
        )


def test_resource_monitor_records_os_rss() -> None:
    with monitor_resources() as res:
        _ = [i for i in range(1000)]
    assert res[0].process_rss_mb >= 0.0
    assert res[0].peak_process_rss_mb >= 0.0

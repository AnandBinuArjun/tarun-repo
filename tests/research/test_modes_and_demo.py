"""Regression tests for execution modes, runtime containment gate, dynamic reports, and demo study."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from aipt.experiment_runner import execute_bloghub_workflow
from aipt.report_generator import generate_all_reports
from scripts.generate_demo_study import DEMO_PROVENANCE, generate_demo_study

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_real_and_final_modes_require_runtime_containment(tmp_path: Path) -> None:
    for mode in ("real_bloghub", "final_comparison"):
        with pytest.raises(RuntimeError, match="runtime containment not verified"):
            execute_bloghub_workflow(
                FIXTURES_DIR / "synthetic_observations.json",
                FIXTURES_DIR / "synthetic_labels.json",
                FIXTURES_DIR / "synthetic_ground_truth.json",
                [FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"],
                tmp_path / mode,
                seeds=[42],
                mode=mode,
            )


def test_unsupported_execution_mode_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unsupported execution mode"):
        execute_bloghub_workflow(
            FIXTURES_DIR / "synthetic_observations.json",
            FIXTURES_DIR / "synthetic_labels.json",
            FIXTURES_DIR / "synthetic_ground_truth.json",
            [FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"],
            tmp_path / "bad",
            seeds=[42],
            mode="invalid_mode",
        )


def test_cli_real_mode_rejects_default_synthetic_fixtures() -> None:
    env = {**os.environ, "PYTHONPATH": f"src{os.pathsep}."}
    proc = subprocess.run(
        [sys.executable, "scripts/run_bloghub_experiment.py", "--mode", "real_bloghub"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert proc.returncode != 0
    assert "requires explicit input paths" in proc.stderr


def test_dynamic_reports_render_manual_and_reviews_and_null_blocked_llm_time(tmp_path: Path) -> None:
    workflow_result = {
        "mode": "final_comparison",
        "provenance": "REAL_BLOGHUB_EXPERIMENT",
        "preflight": {
            "os": "Linux",
            "python_version": "3.12",
            "cpu_count": 4,
            "packages": {"torch": "2.5.1", "cuda_available": False, "scikit_learn": "1.5.2"},
        },
        "lab": {"lab_manifest": {"lab_id": "bloghub-lab-01", "runtime_containment_verified": True}},
        "manual_baseline": {
            "locked": True,
            "assessor_pseudonym": "assessor-01",
            "active_seconds": 120.5,
            "findings": [{"canonical_key": "k1"}],
            "tp": 1,
            "fp": 0,
            "fn": 1,
            "precision": 1.0,
            "recall": 0.5,
            "f1": 0.6667,
            "coverage": 0.5,
        },
        "reviews": [
            {"decision": "confirmed", "active_seconds": 45.0, "beyond_manual": True},
            {"decision": "rejected", "active_seconds": 15.0, "beyond_manual": False},
        ],
        "benchmark": {
            "experiment_id": "exp-dyn-01",
            "runs": [
                {
                    "model": "vuln_reason",
                    "status": "blocked_ollama_unavailable",
                    "error": "connection_failure",
                    "inference_seconds": 2.01,
                }
            ],
            "failures": [{"model": "vuln_reason", "status": "blocked_ollama_unavailable"}],
        },
    }
    generate_all_reports(workflow_result, tmp_path, is_synthetic=False)
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["watermark"] == "REAL_BLOGHUB_EXPERIMENT"
    assert summary["models"]["manual"]["status"] == "locked (assessor-01)"
    assert summary["models"]["vuln_reason"]["inference_seconds"] is None
    assert "Additional verified vulnerabilities beyond manual baseline: `1`" in (tmp_path / "RQ2_RESULTS.md").read_text(encoding="utf-8")


def test_generate_demo_study_coherence_and_watermarks(tmp_path: Path) -> None:
    out = generate_demo_study(tmp_path / "demo", seed=42, scenario_count=12)
    summary = out["summary"]
    manifest = out["manifest"]
    assert summary["provenance"] == DEMO_PROVENANCE
    assert manifest["provenance"] == DEMO_PROVENANCE
    assert manifest["random_seed"] == 42
    assert len(manifest["artifact_hashes"]) >= 7
    for actor_key in ("manual", "vuln_forest", "vuln_neural", "vuln_reason"):
        m = summary["metrics"][actor_key]
        assert m["tp"] + m["fn"] == 12
        if m["tp"] + m["fp"] > 0:
            assert m["precision"] == round(m["tp"] / (m["tp"] + m["fp"]), 4)

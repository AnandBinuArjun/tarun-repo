"""Regression tests for Phase 2-7 & 18 provenance-aware report generation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from aipt.report_generator import generate_all_reports
from aipt.report_source import (
    ProvenanceValidationError,
    load_validated_experiment_source,
    validate_manifest_provenance,
    write_report_index,
)


def test_synthetic_manifests_rejected_for_real_modes() -> None:
    syn_manifest = {
        "mode": "synthetic_smoke",
        "experiment_id": "exp-1",
        "provenance": "SYNTHETIC_SMOKE_ONLY",
        "is_synthetic": True,
        "lab_manifest": {"runtime_containment_verified": False},
    }
    assert validate_manifest_provenance(syn_manifest) == "SYNTHETIC_SMOKE_ONLY"
    with pytest.raises(ProvenanceValidationError, match="Mode mismatch"):
        validate_manifest_provenance(syn_manifest, expected_mode="real_bloghub")


def test_real_mode_rejects_synthetic_override_and_missing_containment() -> None:
    bad_real = {
        "mode": "real_bloghub",
        "experiment_id": "exp-real-1",
        "provenance": "REAL_BLOGHUB_EXPERIMENT",
        "is_synthetic": True,
        "lab_manifest": {"runtime_containment_verified": True},
    }
    with pytest.raises(ProvenanceValidationError, match="cannot use synthetic"):
        validate_manifest_provenance(bad_real)

    uncontained_real = {
        "mode": "real_bloghub",
        "experiment_id": "exp-real-2",
        "provenance": "REAL_BLOGHUB_EXPERIMENT",
        "is_synthetic": False,
        "lab_manifest": {"runtime_containment_verified": False},
    }
    with pytest.raises(ProvenanceValidationError, match="runtime_containment_verified"):
        validate_manifest_provenance(uncontained_real)


def test_final_comparison_requires_locked_manual_and_reviews() -> None:
    base = {
        "mode": "final_comparison",
        "experiment_id": "exp-fc-1",
        "provenance": "REAL_BLOGHUB_EXPERIMENT",
        "is_synthetic": False,
        "lab_manifest": {"runtime_containment_verified": True},
        "manual_baseline": {"locked": False},
        "reviews": [],
    }
    with pytest.raises(ProvenanceValidationError, match="locked manual_baseline"):
        validate_manifest_provenance(base)

    base["manual_baseline"] = {"locked": True}
    with pytest.raises(ProvenanceValidationError, match="verified review records"):
        validate_manifest_provenance(base)

    base["reviews"] = [{"decision": "confirmed"}]
    assert validate_manifest_provenance(base) == "REAL_BLOGHUB_EXPERIMENT"


def test_report_generator_refuses_caller_provenance_override(tmp_path: Path) -> None:
    wf = {
        "mode": "synthetic_smoke",
        "provenance": "SYNTHETIC_SMOKE_ONLY",
        "preflight": {"os": "Linux", "python_version": "3.12", "cpu_count": 4, "packages": {"torch": "2.5.1", "cuda_available": False, "scikit_learn": "1.5.2"}},
        "lab": {"lab_manifest": {"lab_id": "bloghub-lab-01"}},
        "benchmark": {"experiment_id": "e1", "runs": [], "failures": []},
    }
    with pytest.raises(ValueError, match="Cannot override synthetic mode"):
        generate_all_reports(wf, tmp_path, is_synthetic=False)


def test_load_validated_source_preserves_original_env_and_root_index(tmp_path: Path) -> None:
    manifest_p = tmp_path / "experiments" / "experiment_manifest.json"
    manifest_p.parent.mkdir(parents=True, exist_ok=True)
    manifest_p.write_text(
        json.dumps(
            {
                "mode": "synthetic_smoke",
                "experiment_id": "exp-orig-01",
                "provenance": "SYNTHETIC_SMOKE_ONLY",
                "preflight": {"os": "OriginalRecordedOS", "python_version": "3.12.10"},
                "lab_manifest": {"lab_id": "bloghub-lab-01", "runtime_containment_verified": False},
            }
        ),
        encoding="utf-8",
    )
    loaded = load_validated_experiment_source(manifest_p, expected_experiment_id="exp-orig-01")
    assert loaded["manifest"]["preflight"]["os"] == "OriginalRecordedOS"

    idx = write_report_index(tmp_path)
    assert "Real BlogHub experiment not yet completed" in idx.read_text(encoding="utf-8")
    assert "Real BlogHub experiment not yet completed" in (tmp_path / "FINAL_RESEARCH_REPORT.md").read_text(encoding="utf-8")

"""Authoritative experiment report source selection and provenance validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

VALID_MODES = {"synthetic_smoke", "synthetic_demo", "real_bloghub", "final_comparison"}

MODE_PROVENANCE = {
    "synthetic_smoke": "SYNTHETIC_SMOKE_ONLY",
    "synthetic_demo": "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE",
    "real_bloghub": "REAL_BLOGHUB_EXPERIMENT",
    "final_comparison": "REAL_BLOGHUB_EXPERIMENT",
}


class ProvenanceValidationError(ValueError):
    """Raised when an experiment manifest or report source fails provenance checks."""


def validate_manifest_provenance(
    manifest: dict[str, Any],
    *,
    expected_mode: str | None = None,
    expected_experiment_id: str | None = None,
) -> str:
    """Validate manifest fields and return the authoritative provenance string."""
    mode = manifest.get("mode")
    if mode not in VALID_MODES:
        raise ProvenanceValidationError(f"Manifest missing or invalid mode: {mode!r}")
    if expected_mode is not None and mode != expected_mode:
        raise ProvenanceValidationError(f"Mode mismatch: manifest has {mode!r}, expected {expected_mode!r}")

    exp_id = manifest.get("experiment_id")
    if not exp_id:
        raise ProvenanceValidationError("Manifest missing experiment_id")
    if expected_experiment_id is not None and exp_id != expected_experiment_id:
        raise ProvenanceValidationError(f"Experiment ID mismatch: {exp_id!r} != {expected_experiment_id!r}")

    provenance = manifest.get("provenance")
    expected_prov = MODE_PROVENANCE[mode]
    if provenance != expected_prov:
        raise ProvenanceValidationError(
            f"Provenance mismatch for mode={mode!r}: got {provenance!r}, expected {expected_prov!r}"
        )

    if mode in {"real_bloghub", "final_comparison"}:
        split = manifest.get("split_manifest") or {}
        if split.get("is_synthetic", False) or manifest.get("is_synthetic", False):
            raise ProvenanceValidationError(f"Real mode {mode!r} cannot use synthetic dataset/split")
        lab = manifest.get("lab_manifest") or {}
        if not lab.get("runtime_containment_verified", False):
            raise ProvenanceValidationError(f"Real mode {mode!r} requires runtime_containment_verified == true")
        if mode == "final_comparison":
            mb = manifest.get("manual_baseline")
            if not isinstance(mb, dict) or not mb.get("locked", False):
                raise ProvenanceValidationError("final_comparison requires a locked manual_baseline")
            if not (manifest.get("reviews") or []):
                raise ProvenanceValidationError("final_comparison requires verified review records")

    return str(provenance)


def load_validated_experiment_source(
    manifest_path: Path,
    *,
    expected_mode: str | None = None,
    expected_experiment_id: str | None = None,
) -> dict[str, Any]:
    """Load and validate an authoritative experiment_manifest.json without re-running preflight."""
    if not manifest_path.exists():
        raise ProvenanceValidationError(f"Experiment manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    provenance = validate_manifest_provenance(
        manifest,
        expected_mode=expected_mode,
        expected_experiment_id=expected_experiment_id,
    )
    if not manifest.get("preflight"):
        raise ProvenanceValidationError("Manifest missing recorded runtime environment (preflight)")
    if not manifest.get("lab_manifest"):
        raise ProvenanceValidationError("Manifest missing laboratory snapshot metadata (lab_manifest)")
    return {
        "mode": manifest["mode"],
        "provenance": provenance,
        "experiment_id": manifest["experiment_id"],
        "manifest": manifest,
    }


def write_report_index(results_root: Path = Path("results")) -> Path:
    """Generate results/REPORT_INDEX.md and non-ambiguous root status banner."""
    results_root.mkdir(parents=True, exist_ok=True)
    real_status_p = results_root / "real_bloghub" / "manifests" / "REAL_STATUS.json"
    real_state = "PENDING / BLOCKED (no completed real BlogHub experiment)"
    if real_status_p.exists():
        rs = json.loads(real_status_p.read_text(encoding="utf-8"))
        real_state = rs.get("status", real_state)

    final_comp_exists = (results_root / "final_comparison" / "experiments" / "experiment_manifest.json").exists()
    demo_exists = (results_root / "demo_study" / "manifest.json").exists()
    smoke_exists = (results_root / "synthetic_smoke" / "experiments" / "experiment_manifest.json").exists() or (
        results_root / "experiments" / "experiment_manifest.json"
    ).exists()

    lines = [
        "# AIPT-RF Results & Report Index",
        "",
        "## Empirical Research Status (`REAL_BLOGHUB_EXPERIMENT`)",
        "",
        "> **Status**: Real BlogHub experiment not yet completed. No empirically validated final research results are available.",
        "",
        "| Category | Directory | Provenance | Status |",
        "| :--- | :--- | :--- | :--- |",
        f"| **Latest Real Experiment** | `results/real_bloghub/` | `REAL_BLOGHUB_EXPERIMENT` | `{real_state}` |",
        f"| **Final Comparative Experiment** | `results/final_comparison/` | `REAL_BLOGHUB_EXPERIMENT` | `{'COMPLETED' if final_comp_exists else 'PENDING_REAL_TRIALS_AND_HUMAN_BASELINE'}` |",
        f"| **Synthetic Demonstration** | `results/demo_study/` | `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` | `{'AVAILABLE' if demo_exists else 'NOT_GENERATED'}` |",
        f"| **Historical Smoke Tests** | `results/synthetic_smoke/` (and `results/experiments/`) | `SYNTHETIC_SMOKE_ONLY` | `{'AVAILABLE' if smoke_exists else 'NOT_RUN'}` |",
        "",
        "## Pending Prerequisites for Real Research",
        "- Docker Desktop / Compose running isolated BlogHub (`127.0.0.1:5001`) with `runtime_containment_verified == true`.",
        "- Local Ollama (`127.0.0.1:11434`) with `qwen2.5:7b-instruct`.",
        "- Locked human manual baseline (`/manual/sessions`) and blinded human verification (`/findings/{id}/reviews`).",
    ]
    idx_p = results_root / "REPORT_INDEX.md"
    idx_p.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Ensure root FINAL_RESEARCH_REPORT.md never impersonates real empirical results when none exist
    if not final_comp_exists:
        root_final = results_root / "FINAL_RESEARCH_REPORT.md"
        root_final.write_text(
            "# AIPT-RF Final Research Report\n\n"
            "> **Notice**: Real BlogHub experiment not yet completed. No empirically validated final research results are available.\n\n"
            "- See [results/REPORT_INDEX.md](REPORT_INDEX.md) for all experiment directories and provenance.\n"
            "- See [results/demo_study/reports/FINAL_ACADEMIC_REPORT.md](demo_study/reports/FINAL_ACADEMIC_REPORT.md) for the strictly separated `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` presentation study.\n",
            encoding="utf-8",
        )
    return idx_p

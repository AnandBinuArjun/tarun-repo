"""Regenerate reports from a validated experiment manifest without overwriting original host/lab metadata."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from aipt.report_generator import generate_all_reports
from aipt.report_source import ProvenanceValidationError, load_validated_experiment_source
from aipt.visualizations import generate_all_charts


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate validated experiment reports and charts.")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--experiment-id", type=str, default=None)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    manifest_path = args.manifest or (args.results_dir / "experiments" / "experiment_manifest.json")
    all_runs_path = manifest_path.parent / "all_runs.json"
    if not all_runs_path.exists():
        raise SystemExit(f"Missing run records: {all_runs_path}")

    try:
        validated = load_validated_experiment_source(
            manifest_path,
            expected_experiment_id=args.experiment_id,
        )
    except ProvenanceValidationError as exc:
        raise SystemExit(f"Provenance validation failed: {exc}") from exc

    if args.validate_only:
        print(f"Manifest validated: experiment_id={validated['experiment_id']}, mode={validated['mode']}, provenance={validated['provenance']}")
        return 0

    runs_data = json.loads(all_runs_path.read_text(encoding="utf-8"))
    exp_manifest = validated["manifest"]
    workflow_res = {
        "mode": validated["mode"],
        "provenance": validated["provenance"],
        "preflight": exp_manifest["preflight"],
        "lab": {
            "lab_manifest": exp_manifest["lab_manifest"],
            "snapshot_manifest": exp_manifest.get("snapshot_manifest", {}),
        },
        "manual_baseline": exp_manifest.get("manual_baseline"),
        "reviews": exp_manifest.get("reviews"),
        "benchmark": {
            "experiment_id": validated["experiment_id"],
            "runs": runs_data["runs"],
            "failures": exp_manifest.get("failures", []),
            "artifacts": {},
        },
    }
    out_dir = args.results_dir
    charts = generate_all_charts(runs_data["runs"], {}, out_dir / "charts")
    is_syn = validated["mode"] in {"synthetic_smoke", "synthetic_demo"}
    reports = generate_all_reports(workflow_res, out_dir, is_synthetic=is_syn)
    print(f"Regenerated {len(reports)} reports and {len(charts)} charts in {out_dir} (provenance={validated['provenance']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

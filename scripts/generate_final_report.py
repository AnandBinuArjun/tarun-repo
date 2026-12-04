"""Regenerate all research reports and charts from existing results/experiments/all_runs.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from aipt.experiment_runner import prepare_lab_manifests, run_preflight
from aipt.report_generator import generate_all_reports
from aipt.visualizations import generate_all_charts


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate final reports and charts from recorded runs.")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    args = parser.parse_args()

    all_runs_path = args.results_dir / "experiments" / "all_runs.json"
    exp_manifest_path = args.results_dir / "experiments" / "experiment_manifest.json"
    runs_data = json.loads(all_runs_path.read_text(encoding="utf-8"))
    exp_manifest = json.loads(exp_manifest_path.read_text(encoding="utf-8"))

    env_info = run_preflight(args.results_dir)
    lab_info = prepare_lab_manifests(args.results_dir)
    workflow_res = {
        "preflight": env_info,
        "lab": lab_info,
        "benchmark": {
            "experiment_id": runs_data["experiment_id"],
            "runs": runs_data["runs"],
            "failures": exp_manifest.get("failures", []),
            "artifacts": {},
        },
    }
    charts = generate_all_charts(runs_data["runs"], {}, args.results_dir / "charts")
    reports = generate_all_reports(workflow_res, args.results_dir, is_synthetic=any(r.get("is_synthetic") for r in runs_data["runs"]))
    print(f"Regenerated {len(reports)} reports and {len(charts)} charts in {args.results_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

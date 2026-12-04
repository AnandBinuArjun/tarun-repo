"""Single-command runner for the BlogHub controlled evaluation workflow."""

from __future__ import annotations

import argparse
from pathlib import Path

from aipt.experiment_runner import execute_bloghub_workflow
from aipt.report_generator import generate_all_reports
from aipt.visualizations import generate_all_charts


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute AIPT-RF BlogHub evaluation workflow.")
    parser.add_argument("--observations", type=Path, default=Path("data/fixtures/synthetic_observations.json"))
    parser.add_argument("--labels", type=Path, default=Path("data/fixtures/synthetic_labels.json"))
    parser.add_argument("--ground-truth", type=Path, default=Path("data/fixtures/synthetic_ground_truth.json"))
    parser.add_argument("--corpus", type=Path, nargs="+", default=[Path("data/fixtures/synthetic_knowledge/cwe_reference.json")])
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 101, 202, 303, 404])
    args = parser.parse_args()

    res = execute_bloghub_workflow(
        args.observations,
        args.labels,
        args.ground_truth,
        args.corpus,
        args.results_dir,
        seeds=args.seeds,
    )
    charts = generate_all_charts(res["benchmark"]["runs"], res["benchmark"]["artifacts"], args.results_dir / "charts")
    reports = generate_all_reports(res, args.results_dir, is_synthetic=("synthetic" in str(args.observations).lower()))
    print(f"Workflow completed: runs={len(res['benchmark']['runs'])}, charts={len(charts)}, reports={len(reports)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

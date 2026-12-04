"""Single-command runner for the BlogHub controlled evaluation workflow."""

from __future__ import annotations

import argparse
from pathlib import Path

from aipt.experiment_runner import VALID_EXECUTION_MODES, execute_bloghub_workflow
from aipt.report_generator import generate_all_reports
from aipt.visualizations import generate_all_charts

DEFAULT_SYNTHETIC_OBS = Path("data/fixtures/synthetic_observations.json")
DEFAULT_SYNTHETIC_LABELS = Path("data/fixtures/synthetic_labels.json")
DEFAULT_SYNTHETIC_GT = Path("data/fixtures/synthetic_ground_truth.json")
DEFAULT_SYNTHETIC_CORPUS = [Path("data/fixtures/synthetic_knowledge/cwe_reference.json")]


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute AIPT-RF BlogHub evaluation workflow.")
    parser.add_argument("--mode", choices=sorted(VALID_EXECUTION_MODES), default="synthetic_smoke")
    parser.add_argument("--observations", type=Path, default=None)
    parser.add_argument("--labels", type=Path, default=None)
    parser.add_argument("--ground-truth", type=Path, default=None)
    parser.add_argument("--corpus", type=Path, nargs="+", default=None)
    parser.add_argument("--manual-baseline", type=Path, default=None)
    parser.add_argument("--reviews", type=Path, default=None)
    parser.add_argument("--results-dir", type=Path, default=None)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 101, 202, 303, 404])
    args = parser.parse_args()

    is_real_mode = args.mode in {"real_bloghub", "final_comparison"}
    if is_real_mode:
        missing = [
            flag
            for flag, val in [
                ("--observations", args.observations),
                ("--labels", args.labels),
                ("--ground-truth", args.ground_truth),
                ("--corpus", args.corpus),
            ]
            if val is None
        ]
        if missing:
            parser.error(f"Mode {args.mode!r} requires explicit input paths: {', '.join(missing)}")
        obs_path = args.observations
        labels_path = args.labels
        gt_path = args.ground_truth
        corpus_paths = args.corpus
    else:
        obs_path = args.observations or DEFAULT_SYNTHETIC_OBS
        labels_path = args.labels or DEFAULT_SYNTHETIC_LABELS
        gt_path = args.ground_truth or DEFAULT_SYNTHETIC_GT
        corpus_paths = args.corpus or DEFAULT_SYNTHETIC_CORPUS

    default_out = {
        "synthetic_smoke": Path("results"),
        "synthetic_demo": Path("results/demo_study"),
        "real_bloghub": Path("results/real_bloghub"),
        "final_comparison": Path("results/final_comparison"),
    }[args.mode]
    results_dir = args.results_dir or default_out

    res = execute_bloghub_workflow(
        obs_path,
        labels_path,
        gt_path,
        corpus_paths,
        results_dir,
        seeds=args.seeds,
        mode=args.mode,
        manual_baseline_path=args.manual_baseline,
        reviews_path=args.reviews,
    )
    charts = generate_all_charts(res["benchmark"]["runs"], res["benchmark"]["artifacts"], results_dir / "charts")
    reports = generate_all_reports(res, results_dir, is_synthetic=(not is_real_mode))
    print(
        f"Workflow completed (mode={args.mode}, provenance={res['provenance']}): "
        f"runs={len(res['benchmark']['runs'])}, charts={len(charts)}, reports={len(reports)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

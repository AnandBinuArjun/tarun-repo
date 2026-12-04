"""Run VulnForest, VulnNeural, and VulnReason sequentially for a specified seed list."""

from __future__ import annotations

import argparse
from pathlib import Path

from aipt.experiment_runner import VALID_EXECUTION_MODES, execute_bloghub_workflow


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all three AI models sequentially.")
    parser.add_argument("--mode", choices=sorted(VALID_EXECUTION_MODES), default="synthetic_smoke")
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, nargs="+", required=True)
    parser.add_argument("--manual-baseline", type=Path, default=None)
    parser.add_argument("--reviews", type=Path, default=None)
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
        mode=args.mode,
        manual_baseline_path=args.manual_baseline,
        reviews_path=args.reviews,
    )
    bench = res["benchmark"]
    print(f"Completed {len(bench['runs'])} runs (mode={args.mode}); failures={len(bench['failures'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

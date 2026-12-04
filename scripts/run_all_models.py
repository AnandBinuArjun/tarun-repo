"""Run VulnForest, VulnNeural, and VulnReason sequentially for a specified seed list."""

from __future__ import annotations

import argparse
from pathlib import Path

from aipt.benchmark import run_repeated_benchmark
from aipt.ingest import import_ground_truth, import_labels, import_observations
from aipt.split import create_grouped_split


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all three AI models sequentially.")
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, nargs="+", required=True)
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 101, 202, 303, 404])
    args = parser.parse_args()

    obs_res = import_observations(args.observations)
    labels, _ = import_labels(args.labels, {o.observation_id for o in obs_res.accepted})
    gt = import_ground_truth(args.ground_truth)
    split = create_grouped_split(obs_res.accepted, seed=42)

    out = run_repeated_benchmark(obs_res.accepted, labels, split, gt, args.corpus, args.results_dir, seeds=args.seeds)
    print(f"Completed {len(out['runs'])} runs; failures={len(out['failures'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

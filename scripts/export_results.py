"""Export aggregated evaluation metrics (JSON and CSV) from prediction artifacts."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from aipt.evaluate import evaluate_findings
from aipt.ingest import import_ground_truth
from aipt.schemas import Finding


def main() -> int:
    parser = argparse.ArgumentParser(description="Export AIPT-RF evaluation summary to JSON and CSV.")
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("artifacts/export"))
    args = parser.parse_args()

    gt = import_ground_truth(args.ground_truth)
    args.out.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    for run_file in sorted(args.predictions_dir.glob("run_*.json")):
        run_meta = json.loads(run_file.read_text(encoding="utf-8"))
        run_id = run_meta["run_id"]
        findings_file = args.predictions_dir / f"findings_{run_id}.json"
        if not findings_file.exists():
            continue
        findings = [Finding.model_validate(item) for item in json.loads(findings_file.read_text(encoding="utf-8"))]
        summary = evaluate_findings(findings, gt)
        rows.append(
            {
                "run_id": run_id,
                "method": run_meta["method"],
                "model_version": run_meta["model_version"],
                "seed": run_meta.get("seed"),
                "wall_seconds": run_meta.get("wall_seconds"),
                **summary.__dict__,
            }
        )

    json_out = args.out / "evaluation_summary.json"
    json_out.write_text(json.dumps({"runs": rows}, indent=2), encoding="utf-8")

    csv_out = args.out / "evaluation_summary.csv"
    fieldnames = [
        "run_id",
        "method",
        "model_version",
        "seed",
        "wall_seconds",
        "tp",
        "fp",
        "fn",
        "unknown_matched",
        "abstentions",
        "total_candidates",
        "precision",
        "recall",
        "f1",
        "false_discovery_rate",
        "coverage",
        "abstention_rate",
    ]
    with csv_out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k) for k in fieldnames})

    print(f"Exported {len(rows)} run summaries to {json_out} and {csv_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

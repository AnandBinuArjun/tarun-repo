"""Export aggregated evaluation metrics (JSON and CSV) with synthetic/real watermarks and provenance."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from aipt.evaluate import evaluate_findings
from aipt.ingest import import_ground_truth
from aipt.schemas import Finding, canonical_json_bytes, sha256_hex


def main() -> int:
    parser = argparse.ArgumentParser(description="Export AIPT-RF evaluation summary to JSON and CSV.")
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--observations", type=Path, required=False, default=None)
    parser.add_argument("--out", type=Path, default=Path("artifacts/export"))
    args = parser.parse_args()

    gt = import_ground_truth(args.ground_truth)
    is_synthetic = any(bool(g.evidence.get("synthetic")) for g in gt)
    watermark = "SYNTHETIC_SMOKE_ONLY" if is_synthetic else "REAL_LAB_EXPERIMENT"

    obs_count: int | None = None
    if args.observations is not None and args.observations.exists():
        raw_obs = json.loads(args.observations.read_text(encoding="utf-8"))
        items = raw_obs.get("observations") if isinstance(raw_obs, dict) else raw_obs
        obs_count = len(items)

    args.out.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    for run_file in sorted(args.predictions_dir.glob("run_*.json")):
        run_meta = json.loads(run_file.read_text(encoding="utf-8"))
        run_id = run_meta["run_id"]
        findings_file = args.predictions_dir / f"findings_{run_id}.json"
        if not findings_file.exists():
            continue
        findings = [Finding.model_validate(item) for item in json.loads(findings_file.read_text(encoding="utf-8"))]
        summary = evaluate_findings(findings, gt, observation_count=obs_count)
        rows.append(
            {
                "watermark": watermark,
                "run_id": run_id,
                "method": run_meta["method"],
                "model_version": run_meta["model_version"],
                "seed": run_meta.get("seed"),
                "wall_seconds": run_meta.get("wall_seconds"),
                **summary.__dict__,
            }
        )

    payload = {"watermark": watermark, "runs": rows}
    json_out = args.out / "evaluation_summary.json"
    json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    csv_out = args.out / "evaluation_summary.csv"
    fieldnames = [
        "watermark",
        "run_id",
        "method",
        "model_version",
        "seed",
        "wall_seconds",
        "tp",
        "fp",
        "fn",
        "pending_review",
        "disputed",
        "unassessable_matched",
        "abstentions",
        "total_candidates",
        "confirmed_present_total",
        "confirmed_absent_total",
        "precision",
        "candidate_precision_lower_bound",
        "recall",
        "f1",
        "false_discovery_rate",
        "coverage",
        "candidate_output_rate",
        "abstention_rate",
    ]
    with csv_out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k) for k in fieldnames})

    manifest_out = args.out / "export_manifest.json"
    manifest_out.write_text(
        json.dumps(
            {
                "watermark": watermark,
                "evaluation_summary_json_sha256": sha256_hex(json_out.read_bytes()),
                "evaluation_summary_csv_sha256": sha256_hex(csv_out.read_bytes()),
                "run_ids": [r["run_id"] for r in rows],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Exported {len(rows)} run summaries ({watermark}) to {json_out} and {csv_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Isolated synthetic demonstration study generator (Phase 10).

Generates deterministic illustrative datasets, findings, metrics derived from those
findings, simulated manual/review records, charts, and watermarked reports under
results/demo_study/ with provenance = 'SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE'.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from openpyxl import Workbook

DEMO_PROVENANCE = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"
GENERATOR_VERSION = "1.0.0"


def _compute_metrics(findings: list[dict[str, Any]], planted_keys: set[str]) -> dict[str, Any]:
    """Derive TP, FP, FN, precision, recall, F1 directly from generated finding records."""
    pred_keys = {f["canonical_key"] for f in findings if not f.get("abstained", False)}
    tp = len(pred_keys & planted_keys)
    fp = len(pred_keys - planted_keys)
    fn = len(planted_keys - pred_keys)
    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else None
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else None
    f1 = (
        round((2 * precision * recall) / (precision + recall), 4)
        if precision is not None and recall is not None and (precision + recall) > 0
        else None
    )
    return {
        "total_candidates": len(pred_keys),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "coverage": recall,
    }


def generate_demo_study(
    output_dir: Path = Path("results/demo_study"),
    *,
    seed: int = 42,
    scenario_count: int = 20,
    manual_sensitivity: float = 0.65,
    forest_sensitivity: float = 0.75,
    neural_sensitivity: float = 0.70,
    reason_sensitivity: float = 0.80,
) -> dict[str, Any]:
    """Generate a coherent, strictly watermarked synthetic demonstration study."""
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    charts_dir = output_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    cwes = ["CWE-89", "CWE-79", "CWE-287", "CWE-639", "CWE-352", "CWE-22"]
    scenarios = [
        {
            "scenario_id": f"demo-scen-{i:02d}",
            "canonical_key": f"bloghub-lab-01|demo-snap-01|comp-{i % 5}|/route/{i}|{cwes[i % len(cwes)]}",
            "cwe": cwes[i % len(cwes)],
            "evidence_id": f"demo-obs-{i:02d}",
            "is_synthetic": True,
        }
        for i in range(1, scenario_count + 1)
    ]
    planted_keys = {s["canonical_key"] for s in scenarios}

    def _sample_findings(actor: str, sensitivity: float, fp_count: int, abstention_prob: float) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for s in scenarios:
            if rng.random() < abstention_prob:
                out.append(
                    {
                        "actor": actor,
                        "canonical_key": s["canonical_key"],
                        "cwe": s["cwe"],
                        "evidence_ids": [s["evidence_id"]],
                        "abstained": True,
                        "is_synthetic": True,
                    }
                )
            elif rng.random() < sensitivity:
                out.append(
                    {
                        "actor": actor,
                        "canonical_key": s["canonical_key"],
                        "cwe": s["cwe"],
                        "evidence_ids": [s["evidence_id"]],
                        "abstained": False,
                        "is_synthetic": True,
                    }
                )
        for j in range(fp_count):
            out.append(
                {
                    "actor": actor,
                    "canonical_key": f"bloghub-lab-01|demo-snap-01|fp-comp|/fp/{j}|CWE-200",
                    "cwe": "CWE-200",
                    "evidence_ids": [f"demo-obs-fp-{j:02d}"],
                    "abstained": False,
                    "is_synthetic": True,
                }
            )
        return out

    manual_findings = _sample_findings("simulated-assessor-01", manual_sensitivity, fp_count=1, abstention_prob=0.0)
    forest_findings = _sample_findings("VulnForest", forest_sensitivity, fp_count=2, abstention_prob=0.05)
    neural_findings = _sample_findings("VulnNeural", neural_sensitivity, fp_count=2, abstention_prob=0.05)
    reason_findings = _sample_findings("VulnReason", reason_sensitivity, fp_count=1, abstention_prob=0.10)

    manual_metrics = _compute_metrics(manual_findings, planted_keys)
    forest_metrics = _compute_metrics(forest_findings, planted_keys)
    neural_metrics = _compute_metrics(neural_findings, planted_keys)
    reason_metrics = _compute_metrics(reason_findings, planted_keys)

    manual_keys = {f["canonical_key"] for f in manual_findings if not f["abstained"]}
    reviews: list[dict[str, Any]] = []
    for actor, flist in [("VulnForest", forest_findings), ("VulnNeural", neural_findings), ("VulnReason", reason_findings)]:
        for f in flist:
            if f["abstained"]:
                continue
            in_planted = f["canonical_key"] in planted_keys
            beyond_manual = in_planted and (f["canonical_key"] not in manual_keys)
            reviews.append(
                {
                    "model": actor,
                    "canonical_key": f["canonical_key"],
                    "reviewer": "simulated-reviewer-01",
                    "decision": "confirmed" if in_planted else "rejected",
                    "beyond_manual": beyond_manual,
                    "simulated_review_seconds": round(rng.uniform(25.0, 75.0), 2),
                    "is_synthetic": True,
                }
            )

    summary = {
        "provenance": DEMO_PROVENANCE,
        "experiment_id": f"demo-exp-seed-{seed}",
        "generator_version": GENERATOR_VERSION,
        "random_seed": seed,
        "scenario_count": scenario_count,
        "simulated_timings_seconds": {
            "manual_active_seconds": round(rng.uniform(900.0, 1400.0), 2),
            "vuln_forest_inference_seconds": round(rng.uniform(0.05, 0.25), 4),
            "vuln_neural_inference_seconds": round(rng.uniform(0.10, 0.45), 4),
            "vuln_reason_inference_seconds": round(rng.uniform(18.0, 35.0), 2),
        },
        "metrics": {
            "manual": manual_metrics,
            "vuln_forest": forest_metrics,
            "vuln_neural": neural_metrics,
            "vuln_reason": reason_metrics,
        },
        "rq2_additional_confirmed": {
            m: sum(1 for r in reviews if r["model"] == m and r["decision"] == "confirmed" and r["beyond_manual"])
            for m in ["VulnForest", "VulnNeural", "VulnReason"]
        },
        "rq3_simulated_review_seconds": round(sum(r["simulated_review_seconds"] for r in reviews), 2),
        "is_synthetic": True,
    }

    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (output_dir / "findings.json").write_text(
        json.dumps(
            {
                "provenance": DEMO_PROVENANCE,
                "manual": manual_findings,
                "vuln_forest": forest_findings,
                "vuln_neural": neural_findings,
                "vuln_reason": reason_findings,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (output_dir / "reviews.json").write_text(json.dumps({"provenance": DEMO_PROVENANCE, "reviews": reviews}, indent=2), encoding="utf-8")

    with (output_dir / "summary.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Watermark", DEMO_PROVENANCE, "Seed", seed])
        w.writerow(["Model", "TP", "FP", "FN", "Precision", "Recall", "F1"])
        for label, m in [
            ("Manual (simulated-assessor-01)", manual_metrics),
            ("VulnForest", forest_metrics),
            ("VulnNeural", neural_metrics),
            ("VulnReason", reason_metrics),
        ]:
            w.writerow([label, m["tp"], m["fp"], m["fn"], m["precision"], m["recall"], m["f1"]])

    wb = Workbook()
    ws = wb.active
    ws.title = "SYNTHETIC_DEMO"
    ws.append(["PROVENANCE", DEMO_PROVENANCE])
    ws.append(["Model", "TP", "FP", "FN", "Precision", "Recall", "F1"])
    for label, m in [
        ("Manual (simulated-assessor-01)", manual_metrics),
        ("VulnForest", forest_metrics),
        ("VulnNeural", neural_metrics),
        ("VulnReason", reason_metrics),
    ]:
        ws.append([label, m["tp"], m["fp"], m["fn"], m["precision"], m["recall"], m["f1"]])
    wb.save(output_dir / "demo_results.xlsx")

    chart_path = charts_dir / "demo_f1_comparison.png"
    fig, ax = plt.subplots(figsize=(7, 4))
    names = ["Manual", "VulnForest", "VulnNeural", "VulnReason"]
    vals = [manual_metrics["f1"] or 0.0, forest_metrics["f1"] or 0.0, neural_metrics["f1"] or 0.0, reason_metrics["f1"] or 0.0]
    ax.bar(names, vals)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("F1 Score (Simulated)")
    ax.set_title(f"F1 Comparison — {DEMO_PROVENANCE}")
    fig.savefig(chart_path, dpi=120, bbox_inches="tight")
    plt.close(fig)

    with PdfPages(output_dir / "DEMO_STUDY_REPORT.pdf") as pdf:
        fig = plt.figure(figsize=(8.5, 11))
        fig.text(0.08, 0.92, f"AIPT-RF Demo Study ({DEMO_PROVENANCE})", fontsize=13, fontweight="bold")
        fig.text(0.08, 0.88, f"Seed: {seed} | Scenarios: {scenario_count}", fontsize=10)
        y = 0.82
        for label, m in [
            ("Manual (simulated-assessor-01)", manual_metrics),
            ("VulnForest", forest_metrics),
            ("VulnNeural", neural_metrics),
            ("VulnReason", reason_metrics),
        ]:
            fig.text(0.08, y, f"{label}: TP={m['tp']} FP={m['fp']} FN={m['fn']} F1={m['f1']}", fontsize=9)
            y -= 0.04
        pdf.savefig(fig)
        plt.close(fig)

    report_md = "\n".join(
        [
            f"# AIPT-RF Synthetic Demonstration Study",
            "",
            f"> **PROVENANCE**: `{DEMO_PROVENANCE}`",
            f"> Generated by `scripts/generate_demo_study.py` v{GENERATOR_VERSION} with `seed={seed}`, `scenario_count={scenario_count}`.",
            "",
            "| Actor | TP | FP | FN | Precision | Recall | F1 |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
            *[
                f"| {label} | {m['tp']} | {m['fp']} | {m['fn']} | {m['precision']} | {m['recall']} | {m['f1']} |"
                for label, m in [
                    ("Manual (`simulated-assessor-01`)", manual_metrics),
                    ("VulnForest", forest_metrics),
                    ("VulnNeural", neural_metrics),
                    ("VulnReason", reason_metrics),
                ]
            ],
        ]
    )
    (output_dir / "DEMO_STUDY_REPORT.md").write_text(report_md + "\n", encoding="utf-8")

    artifact_hashes = {}
    for p in sorted(output_dir.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            artifact_hashes[p.relative_to(output_dir).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()

    manifest = {
        "provenance": DEMO_PROVENANCE,
        "generator_version": GENERATOR_VERSION,
        "random_seed": seed,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "synthetic_scenario_count": scenario_count,
        "parameters": {
            "manual_sensitivity": manual_sensitivity,
            "forest_sensitivity": forest_sensitivity,
            "neural_sensitivity": neural_sensitivity,
            "reason_sensitivity": reason_sensitivity,
        },
        "artifact_hashes": artifact_hashes,
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"summary": summary, "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate isolated synthetic demonstration study.")
    parser.add_argument("--out", type=Path, default=Path("results/demo_study"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scenarios", type=int, default=20)
    args = parser.parse_args()
    out = generate_demo_study(args.out, seed=args.seed, scenario_count=args.scenarios)
    print(f"Generated {DEMO_PROVENANCE} in {args.out} (artifacts={len(out['manifest']['artifact_hashes'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

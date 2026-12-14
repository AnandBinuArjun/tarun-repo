"""Isolated synthetic demonstration study generator (Phase 8-10 & Section 20).

Generates deterministic illustrative datasets (20 planted vulnerabilities + 12
non-vulnerable control scenarios), 5 repeated model trials (seeds 42, 101, 202,
303, 404), simulated human assessment & verification records, vulnerability
comparison matrices, timing breakdowns, descriptive statistics, and Excel/JSON
exports under results/demo_study/ with provenance:
    'SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE'
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openpyxl import Workbook

DEMO_PROVENANCE = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"
GENERATOR_VERSION = "2.0.0"
DEFAULT_SEEDS = [42, 101, 202, 303, 404]


def _compute_binary_metrics(
    pred_keys: set[str],
    planted_keys: set[str],
    control_keys: set[str],
    abstained_count: int = 0,
    total_evaluated: int = 32,
) -> dict[str, Any]:
    tp = len(pred_keys & planted_keys)
    fp = len(pred_keys - planted_keys)
    fn = len(planted_keys - pred_keys)
    tn = len(control_keys - pred_keys)
    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else None
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else None
    f1 = (
        round((2 * precision * recall) / (precision + recall), 4)
        if precision is not None and recall is not None and (precision + recall) > 0
        else None
    )
    denom_acc = tp + tn + fp + fn
    accuracy = round((tp + tn) / denom_acc, 4) if denom_acc > 0 else None
    specificity = round(tn / (tn + fp), 4) if (tn + fp) > 0 else None
    fpr = round(fp / (fp + tn), 4) if (fp + tn) > 0 else None
    fnr = round(fn / (fn + tp), 4) if (fn + tp) > 0 else None
    fdr = round(fp / (tp + fp), 4) if (tp + fp) > 0 else None
    abstention_rate = round(abstained_count / total_evaluated, 4) if total_evaluated > 0 else None
    return {
        "total_candidates": len(pred_keys),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "specificity": specificity,
        "fpr": fpr,
        "fnr": fnr,
        "fdr": fdr,
        "coverage": recall,
        "abstention_count": abstained_count,
        "abstention_rate": abstention_rate,
    }


def _describe(vals: list[float]) -> dict[str, float | None]:
    if not vals:
        return {"mean": None, "median": None, "std": None, "min": None, "max": None, "iqr": None}
    s = sorted(vals)
    q1 = s[len(s) // 4]
    q3 = s[(3 * len(s)) // 4]
    return {
        "mean": round(statistics.mean(vals), 4),
        "median": round(statistics.median(vals), 4),
        "std": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": round(min(vals), 4),
        "max": round(max(vals), 4),
        "iqr": round(q3 - q1, 4),
    }


def generate_demo_study(
    output_dir: Path = Path("results/demo_study"),
    *,
    seed: int = 42,
    seeds: list[int] | None = None,
) -> dict[str, Any]:
    """Generate the full isolated synthetic demonstration dataset & exports."""
    trial_seeds = seeds or list(DEFAULT_SEEDS)
    rng = random.Random(seed)

    subdirs = [
        "human_assessment",
        "vulnforest",
        "vulnneural",
        "vulnreason",
        "verification",
        "comparisons",
        "statistics",
        "timing",
        "charts",
        "architecture",
        "reports",
        "presentation",
    ]
    for sd in subdirs:
        (output_dir / sd).mkdir(parents=True, exist_ok=True)

    # 20 illustrative planted vulnerabilities + 12 non-vulnerable control scenarios
    vuln_specs = [
        ("V-01", "SQL Injection in Login", "CWE-89", "auth", "/login", "critical", "hard"),
        ("V-02", "SQL Injection in Search", "CWE-89", "search", "/search", "high", "medium"),
        ("V-03", "Stored XSS in Post Body", "CWE-79", "posts", "/post/create", "high", "easy"),
        ("V-04", "Reflected XSS in Comment Preview", "CWE-79", "comments", "/comment/preview", "medium", "medium"),
        ("V-05", "Server-Side Template Injection", "CWE-1336", "templates", "/render", "critical", "hard"),
        ("V-06", "IDOR on Draft Post Edit", "CWE-639", "posts", "/post/edit", "high", "medium"),
        ("V-07", "Broken Access Control on Admin Export", "CWE-284", "admin", "/admin/export", "critical", "medium"),
        ("V-08", "Weak Password Hashing Policy", "CWE-328", "auth", "/register", "medium", "easy"),
        ("V-09", "Predictable Session Token", "CWE-330", "session", "/session", "high", "hard"),
        ("V-10", "Path Traversal in Attachment Download", "CWE-22", "uploads", "/download", "high", "medium"),
        ("V-11", "XXE in XML Feed Importer", "CWE-611", "importer", "/import/xml", "high", "hard"),
        ("V-12", "SSRF in Link Preview Fetcher", "CWE-918", "preview", "/fetch", "high", "hard"),
        ("V-13", "Open Redirect on Logout", "CWE-601", "auth", "/logout", "low", "easy"),
        ("V-14", "Exposed .git Metadata Directory", "CWE-538", "static", "/.git/HEAD", "medium", "easy"),
        ("V-15", "Flask Debug Traceback Exposure", "CWE-215", "core", "/debug", "medium", "easy"),
        ("V-16", "Missing Security Headers (CSP/HSTS)", "CWE-693", "headers", "/", "low", "easy"),
        ("V-17", "CSRF on Profile Email Change", "CWE-352", "profile", "/profile/email", "medium", "medium"),
        ("V-18", "Unrestricted File Upload MIME", "CWE-434", "uploads", "/upload", "high", "medium"),
        ("V-19", "Verbose SQL Error Disclosure", "CWE-209", "api", "/api/posts", "low", "easy"),
        ("V-20", "Race Condition in Coupon/Vote Counter", "CWE-362", "voting", "/post/vote", "medium", "hard"),
    ]
    planted_scenarios = [
        {
            "vuln_id": vid,
            "title": title,
            "cwe": cwe,
            "component": comp,
            "location": loc,
            "severity": sev,
            "difficulty": diff,
            "canonical_key": f"bloghub-lab-01|demo-snap-01|{comp}|{loc}|{cwe}",
            "evidence_id": f"demo-obs-{idx:02d}",
            "is_vulnerable": True,
            "is_synthetic": True,
        }
        for idx, (vid, title, cwe, comp, loc, sev, diff) in enumerate(vuln_specs, start=1)
    ]
    control_scenarios = [
        {
            "vuln_id": f"CTRL-{idx:02d}",
            "title": f"Non-Vulnerable Control Endpoint {idx:02d}",
            "cwe": "CWE-000",
            "component": f"ctrl-{idx % 4}",
            "location": f"/health/ctrl-{idx:02d}",
            "severity": "info",
            "difficulty": "control",
            "canonical_key": f"bloghub-lab-01|demo-snap-01|ctrl-{idx % 4}|/health/ctrl-{idx:02d}|CWE-000",
            "evidence_id": f"demo-ctrl-{idx:02d}",
            "is_vulnerable": False,
            "is_synthetic": True,
        }
        for idx in range(1, 13)
    ]
    all_scenarios = planted_scenarios + control_scenarios
    planted_keys = {s["canonical_key"] for s in planted_scenarios}
    control_keys = {s["canonical_key"] for s in control_scenarios}

    dataset_payload = {
        "provenance": DEMO_PROVENANCE,
        "dataset_id": f"demo-dataset-seed-{seed}",
        "planted_count": len(planted_scenarios),
        "control_count": len(control_scenarios),
        "scenarios": all_scenarios,
    }
    (output_dir / "dataset.json").write_text(json.dumps(dataset_payload, indent=2), encoding="utf-8")
    (output_dir / "ground_truth.json").write_text(
        json.dumps({"provenance": DEMO_PROVENANCE, "ground_truth": planted_scenarios}, indent=2),
        encoding="utf-8",
    )

    # Realistic trade-offs:
    # - Human: high precision, misses some deep/subtle automated patterns (e.g., 14/20), 1 FP, ~2140s active
    # - VulnForest: fast (~0.14s inference), misses unfamiliar/hard patterns (13-15/20), 2-3 FPs
    # - VulnNeural: captures complex interactions (15-16/20), 3-4 FPs, ~0.35s inference
    # - VulnReason: strongest contextual recall (16-18/20), 1-2 FPs, slower (~24-31s inference), occasional abstention
    human_detected_ids = {
        "V-01", "V-02", "V-03", "V-04", "V-06", "V-07", "V-08",
        "V-10", "V-13", "V-14", "V-15", "V-16", "V-17", "V-18",
    }
    human_findings = [
        {
            "finding_id": f"HUM-{s['vuln_id']}",
            "actor": "simulated-assessor-01",
            "canonical_key": s["canonical_key"],
            "cwe": s["cwe"],
            "severity": s["severity"],
            "evidence_ids": [s["evidence_id"]],
            "abstained": False,
            "is_synthetic": True,
        }
        for s in planted_scenarios
        if s["vuln_id"] in human_detected_ids
    ] + [
        {
            "finding_id": "HUM-FP-01",
            "actor": "simulated-assessor-01",
            "canonical_key": control_scenarios[0]["canonical_key"],
            "cwe": "CWE-200",
            "severity": "low",
            "evidence_ids": [control_scenarios[0]["evidence_id"]],
            "abstained": False,
            "is_synthetic": True,
        }
    ]
    human_pred_keys = {f["canonical_key"] for f in human_findings}
    human_metrics = _compute_binary_metrics(human_pred_keys, planted_keys, control_keys, abstained_count=0)
    human_timing = {
        "provenance": DEMO_PROVENANCE,
        "assessor_pseudonym": "simulated-assessor-01",
        "simulated_phase_seconds": {
            "scope_and_recon": 240.0,
            "application_mapping": 320.0,
            "evidence_collection": 380.0,
            "vulnerability_identification": 720.0,
            "manual_validation": 310.0,
            "reporting": 170.0,
        },
    }
    human_timing["total_active_seconds"] = round(sum(human_timing["simulated_phase_seconds"].values()), 2)
    (output_dir / "human_assessment" / "findings.json").write_text(json.dumps({"provenance": DEMO_PROVENANCE, "findings": human_findings}, indent=2), encoding="utf-8")
    (output_dir / "human_assessment" / "timing.json").write_text(json.dumps(human_timing, indent=2), encoding="utf-8")
    (output_dir / "human_assessment" / "metrics.json").write_text(json.dumps({"provenance": DEMO_PROVENANCE, **human_metrics}, indent=2), encoding="utf-8")

    def _simulate_model(
        model_key: str,
        dir_name: str,
        base_tp_prob_easy: float,
        base_tp_prob_hard: float,
        fp_pool_indices: list[int],
        train_range: tuple[float, float],
        infer_range: tuple[float, float],
        cpu_range: tuple[float, float],
        mem_range: tuple[float, float],
        abstain_prob: float,
    ) -> dict[str, Any]:
        runs: list[dict[str, Any]] = []
        last_findings: list[dict[str, Any]] = []
        for t_seed in trial_seeds:
            trng = random.Random(t_seed * 17 + len(model_key))
            f_list: list[dict[str, Any]] = []
            abstained = 0
            for s in planted_scenarios:
                p_hit = base_tp_prob_easy if s["difficulty"] in {"easy", "medium"} else base_tp_prob_hard
                if trng.random() < abstain_prob:
                    abstained += 1
                    f_list.append(
                        {
                            "finding_id": f"{model_key}-{t_seed}-{s['vuln_id']}",
                            "actor": model_key,
                            "canonical_key": s["canonical_key"],
                            "cwe": s["cwe"],
                            "severity": s["severity"],
                            "evidence_ids": [s["evidence_id"]],
                            "abstained": True,
                            "is_synthetic": True,
                        }
                    )
                elif trng.random() < p_hit:
                    f_list.append(
                        {
                            "finding_id": f"{model_key}-{t_seed}-{s['vuln_id']}",
                            "actor": model_key,
                            "canonical_key": s["canonical_key"],
                            "cwe": s["cwe"],
                            "severity": s["severity"],
                            "evidence_ids": [s["evidence_id"]],
                            "abstained": False,
                            "is_synthetic": True,
                        }
                    )
            for idx in fp_pool_indices:
                if trng.random() < 0.8:
                    cs = control_scenarios[idx]
                    f_list.append(
                        {
                            "finding_id": f"{model_key}-{t_seed}-FP-{idx}",
                            "actor": model_key,
                            "canonical_key": cs["canonical_key"],
                            "cwe": "CWE-200",
                            "severity": "low",
                            "evidence_ids": [cs["evidence_id"]],
                            "abstained": False,
                            "is_synthetic": True,
                        }
                    )
            pred_keys = {f["canonical_key"] for f in f_list if not f["abstained"]}
            m = _compute_binary_metrics(pred_keys, planted_keys, control_keys, abstained_count=abstained)
            train_s = round(trng.uniform(*train_range), 4)
            infer_s = round(trng.uniform(*infer_range), 4)
            run_rec = {
                "seed": t_seed,
                "model": model_key,
                "status": "completed",
                "training_seconds": train_s,
                "inference_seconds": infer_s,
                "cpu_utilization_pct": round(trng.uniform(*cpu_range), 2),
                "peak_memory_mb": round(trng.uniform(*mem_range), 2),
                **m,
            }
            runs.append(run_rec)
            last_findings = f_list

        agg = {
            "provenance": DEMO_PROVENANCE,
            "model": model_key,
            "runs": runs,
            "mean_metrics": {
                k: round(statistics.mean([r[k] for r in runs if r[k] is not None]), 4)
                for k in ["tp", "fp", "fn", "tn", "precision", "recall", "f1", "accuracy", "specificity", "coverage", "training_seconds", "inference_seconds", "cpu_utilization_pct", "peak_memory_mb", "abstention_rate"]
            },
            "descriptive_stats": {
                k: _describe([float(r[k]) for r in runs if r[k] is not None])
                for k in ["precision", "recall", "f1", "inference_seconds"]
            },
        }
        (output_dir / dir_name / "runs.json").write_text(json.dumps(agg, indent=2), encoding="utf-8")
        (output_dir / dir_name / "findings.json").write_text(json.dumps({"provenance": DEMO_PROVENANCE, "findings": last_findings}, indent=2), encoding="utf-8")
        return {"agg": agg, "representative_findings": last_findings}

    vf_res = _simulate_model("VulnForest", "vulnforest", 0.85, 0.45, [1, 2, 3], (0.28, 0.42), (0.09, 0.16), (48.0, 64.0), (145.0, 175.0), 0.03)
    vn_res = _simulate_model("VulnNeural", "vulnneural", 0.82, 0.65, [2, 4, 5, 6], (2.8, 3.9), (0.22, 0.38), (72.0, 88.0), (310.0, 385.0), 0.04)
    vr_res = _simulate_model("VulnReason", "vulnreason", 0.90, 0.78, [7, 8], (0.0, 0.0), (22.0, 31.0), (82.0, 96.0), (4200.0, 4850.0), 0.06)

    # Verification records for AI findings (seed=404 representative)
    human_true_keys = {f["canonical_key"] for f in human_findings} & planted_keys
    reviews: list[dict[str, Any]] = []
    for model_name, res in [("VulnForest", vf_res), ("VulnNeural", vn_res), ("VulnReason", vr_res)]:
        for f in res["representative_findings"]:
            if f["abstained"]:
                continue
            is_tp = f["canonical_key"] in planted_keys
            beyond_manual = is_tp and (f["canonical_key"] not in human_true_keys)
            reviews.append(
                {
                    "model": model_name,
                    "finding_id": f["finding_id"],
                    "canonical_key": f["canonical_key"],
                    "reviewer": "simulated-reviewer-01",
                    "decision": "confirmed" if is_tp else "rejected",
                    "beyond_manual": beyond_manual,
                    "simulated_review_seconds": round(rng.uniform(35.0, 70.0), 2),
                    "is_synthetic": True,
                }
            )
    total_review_s = round(sum(r["simulated_review_seconds"] for r in reviews), 2)
    per_model_review_s = {
        m: round(sum(r["simulated_review_seconds"] for r in reviews if r["model"] == m), 2)
        for m in ["VulnForest", "VulnNeural", "VulnReason"]
    }
    (output_dir / "verification" / "reviews.json").write_text(json.dumps({"provenance": DEMO_PROVENANCE, "reviews": reviews}, indent=2), encoding="utf-8")

    # Vulnerability Comparison Matrix (20 planted vulnerabilities)
    vf_keys = {f["canonical_key"] for f in vf_res["representative_findings"] if not f["abstained"]}
    vn_keys = {f["canonical_key"] for f in vn_res["representative_findings"] if not f["abstained"]}
    vr_keys = {f["canonical_key"] for f in vr_res["representative_findings"] if not f["abstained"]}
    matrix_rows: list[dict[str, Any]] = []
    for s in planted_scenarios:
        ck = s["canonical_key"]
        h_det = ck in human_true_keys
        f_det = ck in vf_keys
        n_det = ck in vn_keys
        r_det = ck in vr_keys
        matrix_rows.append(
            {
                "vuln_id": s["vuln_id"],
                "title": s["title"],
                "cwe": s["cwe"],
                "component": s["component"],
                "severity": s["severity"],
                "ground_truth": "confirmed_planted_demo",
                "human": h_det,
                "vulnforest": f_det,
                "vulnneural": n_det,
                "vulnreason": r_det,
                "evidence_ref": s["evidence_id"],
                "remediation_status": "demo_documented",
            }
        )
    (output_dir / "comparisons" / "vulnerability_matrix.json").write_text(
        json.dumps({"provenance": DEMO_PROVENANCE, "matrix": matrix_rows}, indent=2),
        encoding="utf-8",
    )

    # Timing Breakdown & Time Savings
    shared_evidence_s = 12.5
    timing_summary = {
        "provenance": DEMO_PROVENANCE,
        "human_total_seconds": human_timing["total_active_seconds"],
        "shared_evidence_acquisition_seconds": shared_evidence_s,
        "models": {},
    }
    for m_name, res in [("VulnForest", vf_res), ("VulnNeural", vn_res), ("VulnReason", vr_res)]:
        mm = res["agg"]["mean_metrics"]
        infer_only = mm["inference_seconds"]
        verif_s = per_model_review_s[m_name]
        ai_assisted_total = round(shared_evidence_s + mm["training_seconds"] + infer_only + verif_s, 2)
        saving_pct = round(((human_timing["total_active_seconds"] - ai_assisted_total) / human_timing["total_active_seconds"]) * 100.0, 2)
        timing_summary["models"][m_name] = {
            "training_seconds": mm["training_seconds"],
            "inference_only_seconds": infer_only,
            "verification_seconds": verif_s,
            "ai_assisted_total_seconds": ai_assisted_total,
            "time_saved_seconds": round(human_timing["total_active_seconds"] - ai_assisted_total, 2),
            "time_saving_pct": saving_pct,
        }
    (output_dir / "timing" / "phase_timings.json").write_text(json.dumps(timing_summary, indent=2), encoding="utf-8")

    # Excel exports: VULNERABILITY_COMPARISON.xlsx and EXPERIMENT_RESULTS.xlsx
    wb_vc = Workbook()
    ws_vc = wb_vc.active
    ws_vc.title = "VulnerabilityMatrix"
    ws_vc.append(["PROVENANCE", DEMO_PROVENANCE])
    ws_vc.append(["VulnID", "Title", "CWE", "Component", "Severity", "Human", "VulnForest", "VulnNeural", "VulnReason", "EvidenceRef"])
    for row in matrix_rows:
        ws_vc.append([row["vuln_id"], row["title"], row["cwe"], row["component"], row["severity"], row["human"], row["vulnforest"], row["vulnneural"], row["vulnreason"], row["evidence_ref"]])
    wb_vc.save(output_dir / "comparisons" / "VULNERABILITY_COMPARISON.xlsx")

    wb_er = Workbook()
    ws_er = wb_er.active
    ws_er.title = "ModelComparison"
    ws_er.append(["PROVENANCE", DEMO_PROVENANCE])
    ws_er.append(["Participant", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1", "Accuracy", "Inference(s)", "AI+Review(s)"])
    ws_er.append(["Human (simulated-assessor-01)", human_metrics["tp"], human_metrics["fp"], human_metrics["fn"], human_metrics["tn"], human_metrics["precision"], human_metrics["recall"], human_metrics["f1"], human_metrics["accuracy"], human_timing["total_active_seconds"], human_timing["total_active_seconds"]])
    for m_name, res in [("VulnForest", vf_res), ("VulnNeural", vn_res), ("VulnReason", vr_res)]:
        mm = res["agg"]["mean_metrics"]
        ws_er.append([m_name, mm["tp"], mm["fp"], mm["fn"], mm["tn"], mm["precision"], mm["recall"], mm["f1"], mm["accuracy"], mm["inference_seconds"], timing_summary["models"][m_name]["ai_assisted_total_seconds"]])
    wb_er.save(output_dir / "comparisons" / "EXPERIMENT_RESULTS.xlsx")

    # Master summary.json
    summary = {
        "provenance": DEMO_PROVENANCE,
        "experiment_id": f"demo-exp-seed-{seed}",
        "generator_version": GENERATOR_VERSION,
        "random_seed": seed,
        "trial_seeds": trial_seeds,
        "scenario_count": len(planted_scenarios),
        "control_count": len(control_scenarios),
        "metrics": {
            "manual": human_metrics,
            "vuln_forest": vf_res["agg"]["mean_metrics"],
            "vuln_neural": vn_res["agg"]["mean_metrics"],
            "vuln_reason": vr_res["agg"]["mean_metrics"],
        },
        "timing": timing_summary,
        "rq2_additional_confirmed": {
            m: sum(1 for r in reviews if r["model"] == m and r["decision"] == "confirmed" and r["beyond_manual"])
            for m in ["VulnForest", "VulnNeural", "VulnReason"]
        },
        "rq3_total_review_seconds": total_review_s,
        "is_synthetic": True,
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Populate statistics/ with descriptive stats across the 5 seeded runs
    stats_payload = {
        "provenance": DEMO_PROVENANCE,
        "trial_seeds": trial_seeds,
        "validity_note": "Five random seeds measure repeated-run consistency only, not independent target applications.",
        "models": {
            "VulnForest": vf_res["agg"]["descriptive_stats"],
            "VulnNeural": vn_res["agg"]["descriptive_stats"],
            "VulnReason": vr_res["agg"]["descriptive_stats"],
        },
    }
    (output_dir / "statistics" / "descriptive_stats.json").write_text(json.dumps(stats_payload, indent=2), encoding="utf-8")
    stat_lines = [
        "# Descriptive Statistical Analysis (Demo Study)",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}`",
        f"> **Validity Note**: {stats_payload['validity_note']}",
        "",
        "| Model | Metric | Mean | Median | Std | Min | Max | IQR |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for m_name, m_stats in stats_payload["models"].items():
        for metric_k, vals in m_stats.items():
            stat_lines.append(
                f"| {m_name} | {metric_k} | {vals['mean']} | {vals['median']} | {vals['std']} | {vals['min']} | {vals['max']} | {vals['iqr']} |"
            )
    (output_dir / "statistics" / "STATISTICAL_ANALYSIS_REPORT.md").write_text("\n".join(stat_lines) + "\n", encoding="utf-8")

    # Readable Markdown reports in every demo_study subfolder
    matrix_md = [
        "# Vulnerability Comparison Matrix (Demo Study)",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}`",
        "",
        "| ID | Title | CWE | Component | Severity | Human | VulnForest | VulnNeural | VulnReason |",
        "| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in matrix_rows:
        matrix_md.append(
            f"| {r['vuln_id']} | {r['title']} | {r['cwe']} | {r['component']} | {r['severity']} | "
            f"{'YES' if r['human'] else 'NO'} | {'YES' if r['vulnforest'] else 'NO'} | "
            f"{'YES' if r['vulnneural'] else 'NO'} | {'YES' if r['vulnreason'] else 'NO'} |"
        )
    (output_dir / "comparisons" / "COMPARATIVE_ANALYSIS_REPORT.md").write_text("\n".join(matrix_md) + "\n", encoding="utf-8")

    hum_md = [
        "# Human Assessment Summary (Simulated Assessor)",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}` (`assessor=simulated-assessor-01`)",
        f"- **TP**: `{human_metrics['tp']}` | **FP**: `{human_metrics['fp']}` | **FN**: `{human_metrics['fn']}` | **Precision**: `{human_metrics['precision']}` | **Recall**: `{human_metrics['recall']}` | **F1**: `{human_metrics['f1']}`",
        f"- **Total Active Duration**: `{human_timing['total_active_seconds']}s`",
        "",
        "| Phase | Duration (s) |",
        "| :--- | ---: |",
        *[f"| {k} | {v} |" for k, v in human_timing["simulated_phase_seconds"].items()],
    ]
    (output_dir / "human_assessment" / "HUMAN_ASSESSMENT_REPORT.md").write_text("\n".join(hum_md) + "\n", encoding="utf-8")

    time_md = [
        "# Execution Time & Efficiency Report (Demo Study)",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}`",
        f"- **Human Total Active Duration**: `{timing_summary['human_total_seconds']}s`",
        f"- **Shared Evidence Acquisition**: `{timing_summary['shared_evidence_acquisition_seconds']}s`",
        "",
        "| Model | Training (s) | Inference Only (s) | Verification (s) | AI+Review Total (s) | Time Saved (s) | Saving (%) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[
            f"| {m_k} | {v['training_seconds']} | {v['inference_only_seconds']} | {v['verification_seconds']} | {v['ai_assisted_total_seconds']} | {v['time_saved_seconds']} | {v['time_saving_pct']}% |"
            for m_k, v in timing_summary["models"].items()
        ],
    ]
    (output_dir / "timing" / "EXECUTION_TIME_REPORT.md").write_text("\n".join(time_md) + "\n", encoding="utf-8")

    ver_md = [
        "# Human Verification Summary (Simulated Reviewer)",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}` (`reviewer=simulated-reviewer-01`)",
        f"- **Total Reviews**: `{len(reviews)}` | **Confirmed**: `{sum(1 for r in reviews if r['decision'] == 'confirmed')}` | **Rejected**: `{sum(1 for r in reviews if r['decision'] == 'rejected')}`",
        f"- **Total Simulated Verification Effort**: `{total_review_s}s`",
        "",
        "| Model | Confirmed Additional Beyond Manual (RQ2) | Simulated Review Time (s) |",
        "| :--- | ---: | ---: |",
        *[
            f"| {m_k} | {summary['rq2_additional_confirmed'][m_k]} | {per_model_review_s[m_k]} |"
            for m_k in ["VulnForest", "VulnNeural", "VulnReason"]
        ],
    ]
    (output_dir / "verification" / "VERIFICATION_SUMMARY.md").write_text("\n".join(ver_md) + "\n", encoding="utf-8")

    for dir_n, m_k, res_obj in [("vulnforest", "VulnForest", vf_res), ("vulnneural", "VulnNeural", vn_res), ("vulnreason", "VulnReason", vr_res)]:
        run_md = [
            f"# {m_k} 5-Seed Runs Summary (Demo Study)",
            "",
            f"> **Provenance**: `{DEMO_PROVENANCE}`",
            "",
            "| Seed | TP | FP | FN | Precision | Recall | F1 | Train (s) | Infer (s) | CPU (%) | Mem (MB) |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            *[
                f"| {r['seed']} | {r['tp']} | {r['fp']} | {r['fn']} | {r['precision']} | {r['recall']} | {r['f1']} | {r['training_seconds']} | {r['inference_seconds']} | {r['cpu_utilization_pct']} | {r['peak_memory_mb']} |"
                for r in res_obj["agg"]["runs"]
            ],
        ]
        (output_dir / dir_n / "MODEL_RUNS_REPORT.md").write_text("\n".join(run_md) + "\n", encoding="utf-8")

    root_md = [
        "# Demo Study Overview",
        "",
        f"> **Provenance**: `{DEMO_PROVENANCE}`",
        f"- **Planted Demo Scenarios**: `{len(planted_scenarios)}` | **Non-Vulnerable Controls**: `{len(control_scenarios)}` | **Seeds**: `{trial_seeds}`",
        "",
        "| Participant | TP | FP | FN | Precision | Recall | F1 | AI+Review (s) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| Human (simulated-assessor-01) | {human_metrics['tp']} | {human_metrics['fp']} | {human_metrics['fn']} | {human_metrics['precision']} | {human_metrics['recall']} | {human_metrics['f1']} | {human_timing['total_active_seconds']} |",
        *[
            f"| {m_k} | {summary['metrics'][s_k]['tp']} | {summary['metrics'][s_k]['fp']} | {summary['metrics'][s_k]['fn']} | {summary['metrics'][s_k]['precision']} | {summary['metrics'][s_k]['recall']} | {summary['metrics'][s_k]['f1']} | {timing_summary['models'][m_k]['ai_assisted_total_seconds']} |"
            for m_k, s_k in [("VulnForest", "vuln_forest"), ("VulnNeural", "vuln_neural"), ("VulnReason", "vuln_reason")]
        ],
    ]
    (output_dir / "DEMO_STUDY_SUMMARY.md").write_text("\n".join(root_md) + "\n", encoding="utf-8")

    # Ensure results/real_bloghub directory scaffold exists honestly
    for rd in ["manifests", "observations", "experiments", "reports"]:
        (Path("results/real_bloghub") / rd).mkdir(parents=True, exist_ok=True)
    (Path("results/real_bloghub/manifests/REAL_STATUS.json")).write_text(
        json.dumps({"provenance": "REAL_BLOGHUB_EXPERIMENT", "status": "BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING"}, indent=2),
        encoding="utf-8",
    )

    artifact_hashes = {
        p.relative_to(output_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(output_dir.rglob("*"))
        if p.is_file() and p.name != "manifest.json"
    }
    manifest = {
        "provenance": DEMO_PROVENANCE,
        "generator_version": GENERATOR_VERSION,
        "random_seed": seed,
        "trial_seeds": trial_seeds,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "synthetic_scenario_count": len(planted_scenarios),
        "control_scenario_count": len(control_scenarios),
        "artifact_hashes": artifact_hashes,
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"summary": summary, "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate complete synthetic demonstration study.")
    parser.add_argument("--out", type=Path, default=Path("results/demo_study"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    out = generate_demo_study(args.out, seed=args.seed)
    print(f"Generated {DEMO_PROVENANCE} in {args.out} (artifacts={len(out['manifest']['artifact_hashes'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

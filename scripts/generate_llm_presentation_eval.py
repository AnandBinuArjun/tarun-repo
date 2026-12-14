"""Scenario-based presentation evaluation generator for the LLM-only AIPT-RF architecture.

Generates internally consistent illustrative evaluation records for:
  - Human manual baseline
  - Qwen 2.5 7B (qwen2.5:7b) — 5 seeds x {RAG-on, RAG-off}
  - Llama 3.1 8B (llama3.1:8b) — 5 seeds x {RAG-on, RAG-off}
  - Mistral 7B (mistral:7b) — 5 seeds x {RAG-on, RAG-off}
  - Deterministic rule-based baseline

Provenance: SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROVENANCE = "SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)"
SEEDS = [42, 101, 202, 303, 404]


def _metrics(tp: int, fp: int, fn: int, tn: int, abstained: int = 0, total: int = 32) -> dict[str, Any]:
    assert tp + fn == 20, f"TP+FN={tp+fn} != 20"
    assert tn + fp == 12, f"TN+FP={tn+fp} != 12"
    prec = round(tp / (tp + fp), 4) if (tp + fp) > 0 else None
    rec = round(tp / (tp + fn), 4) if (tp + fn) > 0 else None
    f1 = round(2 * prec * rec / (prec + rec), 4) if (prec is not None and rec is not None and (prec + rec) > 0) else None
    acc = round((tp + tn) / (tp + tn + fp + fn), 4)
    spec = round(tn / (tn + fp), 4) if (tn + fp) > 0 else None
    fpr = round(fp / (fp + tn), 4) if (fp + tn) > 0 else None
    fnr = round(fn / (fn + tp), 4) if (fn + tp) > 0 else None
    fdr = round(fp / (tp + fp), 4) if (tp + fp) > 0 else None
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "accuracy": acc,
        "specificity": spec,
        "fpr": fpr,
        "fnr": fnr,
        "fdr": fdr,
        "coverage": rec,
        "abstentions": abstained,
        "abstention_rate": round(abstained / total, 4),
    }


def _describe(vals: list[float]) -> dict[str, float]:
    s = sorted(vals)
    q1 = s[len(s) // 4]
    q3 = s[(3 * len(s)) // 4]
    mean_v = statistics.mean(vals)
    std_v = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return {
        "mean": round(mean_v, 4),
        "median": round(statistics.median(vals), 4),
        "std": round(std_v, 4),
        "min": round(min(vals), 4),
        "max": round(max(vals), 4),
        "iqr": round(q3 - q1, 4),
        "cv": round(std_v / mean_v, 4) if mean_v > 0 else 0.0,
    }


def generate_presentation_eval(out_dir: Path = Path("results/presentation_evaluation")) -> dict[str, Any]:
    subdirs = [
        "human", "qwen", "llama", "mistral", "deterministic_baseline",
        "deterministic_verification", "human_verification",
        "vulnerability_matrix", "execution_timings", "resource_utilisation",
        "five_trial_results", "rag_ablation", "verification_ablation",
        "statistics", "rq1", "rq2", "rq3", "charts", "architecture", "reports",
    ]
    for sd in subdirs:
        (out_dir / sd).mkdir(parents=True, exist_ok=True)

    # Ensure live_experiments stays honestly marked BLOCKED
    live_dir = Path("results/live_experiments")
    live_dir.mkdir(parents=True, exist_ok=True)
    (live_dir / "LIVE_STATUS.json").write_text(
        json.dumps({"provenance": "LIVE_LABORATORY_EVALUATION", "status": "BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING"}, indent=2),
        encoding="utf-8",
    )

    # 20 Positive Vulnerability Scenarios (Section 8)
    vuln_specs = [
        ("V-01", "SQL injection", "CWE-89", "auth", "critical"),
        ("V-02", "Stored cross-site scripting", "CWE-79", "posts", "high"),
        ("V-03", "Reflected cross-site scripting", "CWE-79", "search", "medium"),
        ("V-04", "Server-side template injection", "CWE-1336", "templates", "critical"),
        ("V-05", "Insecure direct object reference", "CWE-639", "posts", "high"),
        ("V-06", "Missing authorisation", "CWE-862", "admin", "critical"),
        ("V-07", "Improper access control", "CWE-284", "profile", "high"),
        ("V-08", "Path traversal", "CWE-22", "uploads", "high"),
        ("V-09", "Cross-site request forgery", "CWE-352", "profile", "medium"),
        ("V-10", "Server-side request forgery", "CWE-918", "preview", "high"),
        ("V-11", "XML external entity processing", "CWE-611", "importer", "high"),
        ("V-12", "Hardcoded credentials", "CWE-798", "config", "high"),
        ("V-13", "Sensitive information exposure", "CWE-200", "api", "medium"),
        ("V-14", "Weak password requirements", "CWE-521", "auth", "medium"),
        ("V-15", "Improper authentication", "CWE-287", "auth", "high"),
        ("V-16", "Unrestricted file upload", "CWE-434", "uploads", "high"),
        ("V-17", "Session fixation", "CWE-384", "session", "medium"),
        ("V-18", "Open redirect", "CWE-601", "auth", "low"),
        ("V-19", "Missing security-relevant headers", "CWE-693", "headers", "low"),
        ("V-20", "Improper error handling", "CWE-209", "core", "low"),
    ]
    vulns = [
        {"vuln_id": vid, "name": name, "cwe": cwe, "component": comp, "severity": sev, "ground_truth": "confirmed_present_illustrative", "evidence_ref": f"illustrative-obs-{idx:02d}"}
        for idx, (vid, name, cwe, comp, sev) in enumerate(vuln_specs, start=1)
    ]
    controls = [
        {"vuln_id": f"CTRL-{i:02d}", "name": f"Negative Control {i:02d}", "cwe": "CWE-000", "component": f"ctrl-{i % 4}", "severity": "info", "ground_truth": "confirmed_absent_illustrative", "evidence_ref": f"illustrative-ctrl-{i:02d}"}
        for i in range(1, 13)
    ]

    # Human & Deterministic Baseline representative detections
    human_hits = {"V-01", "V-02", "V-03", "V-05", "V-06", "V-07", "V-08", "V-09", "V-12", "V-13", "V-14", "V-15", "V-18", "V-19", "V-20"}
    det_hits = {"V-01", "V-02", "V-08", "V-12", "V-13", "V-18", "V-19", "V-20"}
    qwen_rep_hits = {"V-01", "V-02", "V-03", "V-04", "V-05", "V-06", "V-07", "V-08", "V-09", "V-10", "V-12", "V-13", "V-14", "V-15", "V-16", "V-18", "V-19", "V-20"}
    llama_rep_hits = {"V-01", "V-02", "V-03", "V-04", "V-05", "V-06", "V-08", "V-09", "V-10", "V-11", "V-12", "V-13", "V-15", "V-16", "V-17", "V-19", "V-20"}
    mistral_rep_hits = {"V-01", "V-02", "V-03", "V-05", "V-06", "V-07", "V-08", "V-10", "V-12", "V-13", "V-14", "V-15", "V-18", "V-19", "V-20"}

    human_m = _metrics(len(human_hits), 1, 20 - len(human_hits), 11, 0)
    det_m = _metrics(len(det_hits), 4, 20 - len(det_hits), 8, 0)

    def _sim_llm(
        key: str,
        display: str,
        tag: str,
        p_rag_on: float,
        p_rag_off: float,
        fp_on_range: tuple[int, int],
        fp_off_range: tuple[int, int],
        load_s: tuple[float, float],
        rag_s: tuple[float, float],
        infer_s: tuple[float, float],
        ver_s: tuple[float, float],
        hum_ver_s: tuple[float, float],
        cpu_r: tuple[float, float],
        ram_r: tuple[float, float],
        tps_r: tuple[float, float],
    ) -> dict[str, Any]:
        trials_on = []
        trials_off = []
        for s in SEEDS:
            rng = random.Random(s * 31 + len(key))
            # RAG-on
            tp_on = min(20, max(10, round(20 * p_rag_on + rng.uniform(-1.0, 1.0))))
            fp_on = rng.randint(*fp_on_range)
            ab_on = rng.randint(0, 2)
            l_s = round(rng.uniform(*load_s), 2)
            r_s = round(rng.uniform(*rag_s), 2)
            i_s = round(rng.uniform(*infer_s), 2)
            dv_s = round(rng.uniform(*ver_s), 2)
            hv_s = round(rng.uniform(*hum_ver_s), 2)
            tot_s = round(l_s + r_s + i_s + dv_s + hv_s, 2)
            trials_on.append({
                "seed": s,
                "rag_enabled": True,
                "loading_seconds": l_s,
                "rag_retrieval_seconds": r_s,
                "inference_seconds": i_s,
                "deterministic_verification_seconds": dv_s,
                "human_verification_seconds": hv_s,
                "total_seconds": tot_s,
                "cpu_pct": round(rng.uniform(*cpu_r), 2),
                "peak_ram_mb": round(rng.uniform(*ram_r), 1),
                "tokens_per_second": round(rng.uniform(*tps_r), 2),
                **_metrics(tp_on, fp_on, 20 - tp_on, 12 - fp_on, ab_on),
            })
            # RAG-off
            tp_off = min(20, max(8, round(20 * p_rag_off + rng.uniform(-1.2, 1.0))))
            fp_off = rng.randint(*fp_off_range)
            ab_off = rng.randint(1, 3)
            i_off = round(i_s * rng.uniform(0.85, 0.96), 2)
            tot_off = round(l_s + i_off + dv_s + hv_s * 1.15, 2)
            trials_off.append({
                "seed": s,
                "rag_enabled": False,
                "loading_seconds": l_s,
                "rag_retrieval_seconds": 0.0,
                "inference_seconds": i_off,
                "deterministic_verification_seconds": dv_s,
                "human_verification_seconds": round(hv_s * 1.15, 2),
                "total_seconds": tot_off,
                "cpu_pct": round(rng.uniform(*cpu_r), 2),
                "peak_ram_mb": round(rng.uniform(*ram_r) * 0.92, 1),
                "tokens_per_second": round(rng.uniform(*tps_r), 2),
                **_metrics(tp_off, fp_off, 20 - tp_off, 12 - fp_off, ab_off),
            })

        def _agg(rows: list[dict[str, Any]]) -> dict[str, Any]:
            keys = ["tp", "fp", "fn", "tn", "precision", "recall", "f1", "accuracy", "specificity", "loading_seconds", "rag_retrieval_seconds", "inference_seconds", "deterministic_verification_seconds", "human_verification_seconds", "total_seconds", "cpu_pct", "peak_ram_mb", "tokens_per_second", "abstention_rate"]
            return {
                "means": {k: round(statistics.mean([r[k] for r in rows]), 4) for k in keys},
                "stats": {k: _describe([float(r[k]) for r in rows]) for k in ["precision", "recall", "f1", "inference_seconds", "total_seconds"]},
            }

        res = {
            "provenance": PROVENANCE,
            "model_id": key,
            "display_name": display,
            "ollama_tag": tag,
            "rag_on_trials": trials_on,
            "rag_off_trials": trials_off,
            "rag_on_summary": _agg(trials_on),
            "rag_off_summary": _agg(trials_off),
        }
        (out_dir / key / "evaluation.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        (out_dir / "five_trial_results" / f"{key}_five_trials.json").write_text(json.dumps(trials_on, indent=2), encoding="utf-8")
        return res

    qwen = _sim_llm("qwen", "Qwen 2.5 7B", "qwen2.5:7b", 0.88, 0.74, (1, 2), (2, 4), (4.2, 5.8), (0.35, 0.55), (21.0, 26.0), (0.04, 0.08), (580.0, 690.0), (80.0, 92.0), (4950.0, 5350.0), (26.0, 32.0))
    llama = _sim_llm("llama", "Llama 3.1 8B", "llama3.1:8b", 0.84, 0.70, (1, 3), (3, 5), (5.0, 6.8), (0.35, 0.55), (25.0, 31.0), (0.04, 0.08), (640.0, 760.0), (84.0, 95.0), (5450.0, 5950.0), (22.0, 27.0))
    mistral = _sim_llm("mistral", "Mistral 7B", "mistral:7b", 0.77, 0.64, (2, 3), (3, 5), (3.8, 5.1), (0.35, 0.55), (17.5, 22.5), (0.04, 0.08), (660.0, 790.0), (76.0, 89.0), (4650.0, 5050.0), (29.0, 35.0))

    # Human phase timings (non-overlapping sum verified)
    human_phases = {
        "scope_preparation": 180.0,
        "reconnaissance": 240.0,
        "application_mapping": 300.0,
        "evidence_collection": 360.0,
        "vulnerability_identification": 780.0,
        "vulnerability_validation": 360.0,
        "report_generation": 180.0,
    }
    human_total = round(sum(human_phases.values()), 2)
    human_out = {"provenance": PROVENANCE, "metrics": human_m, "phases": human_phases, "total_seconds": human_total}
    (out_dir / "human" / "evaluation.json").write_text(json.dumps(human_out, indent=2), encoding="utf-8")
    (out_dir / "deterministic_baseline" / "evaluation.json").write_text(
        json.dumps({"provenance": PROVENANCE, "metrics": det_m, "inference_seconds": 0.14}, indent=2),
        encoding="utf-8",
    )

    # Vulnerability Comparison Matrix (Section 18)
    matrix = []
    for v in vulns:
        vid = v["vuln_id"]
        matrix.append({
            **v,
            "human": vid in human_hits,
            "qwen": vid in qwen_rep_hits,
            "llama": vid in llama_rep_hits,
            "mistral": vid in mistral_rep_hits,
            "deterministic_baseline": vid in det_hits,
            "verification_status": "SUPPORTED" if (vid in qwen_rep_hits or vid in llama_rep_hits or vid in mistral_rep_hits) else "INCONCLUSIVE",
            "remediation_priority": v["severity"],
        })
    (out_dir / "vulnerability_matrix" / "matrix.json").write_text(json.dumps({"provenance": PROVENANCE, "matrix": matrix, "controls": controls}, indent=2), encoding="utf-8")

    # Execution timings summary + CSV (Section 16)
    shared_prep = 10.5
    timings = {
        "provenance": PROVENANCE,
        "shared_prep_seconds": shared_prep,
        "human_total_seconds": human_total,
        "models": {},
    }
    for key, obj in [("qwen", qwen), ("llama", llama), ("mistral", mistral)]:
        mm = obj["rag_on_summary"]["means"]
        tot = round(shared_prep + mm["total_seconds"], 2)
        sav = round(((human_total - tot) / human_total) * 100.0, 2)
        timings["models"][key] = {
            "loading_seconds": mm["loading_seconds"],
            "rag_retrieval_seconds": mm["rag_retrieval_seconds"],
            "inference_seconds": mm["inference_seconds"],
            "deterministic_verification_seconds": mm["deterministic_verification_seconds"],
            "human_verification_seconds": mm["human_verification_seconds"],
            "total_assessment_seconds": tot,
            "time_saving_pct": sav,
        }
    (out_dir / "execution_timings" / "execution_timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
    with (out_dir / "execution_timings" / "execution_timings.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Method", "Loading(s)", "RAG(s)", "Inference(s)", "DetVerif(s)", "HumanVerif(s)", "Total(s)", "TimeSaving(%)"])
        w.writerow(["Human", 0, 0, human_total, 0, 0, human_total, 0.0])
        for k, v in timings["models"].items():
            w.writerow([k, v["loading_seconds"], v["rag_retrieval_seconds"], v["inference_seconds"], v["deterministic_verification_seconds"], v["human_verification_seconds"], v["total_assessment_seconds"], v["time_saving_pct"]])

    # RQ1 / RQ2 / RQ3 JSON summaries
    rq2_add = {
        "qwen": sorted(qwen_rep_hits - human_hits),
        "llama": sorted(llama_rep_hits - human_hits),
        "mistral": sorted(mistral_rep_hits - human_hits),
    }
    (out_dir / "rq2" / "additional_vulnerabilities.json").write_text(
        json.dumps({"provenance": PROVENANCE, "beyond_manual": rq2_add, "counts": {k: len(v) for k, v in rq2_add.items()}}, indent=2),
        encoding="utf-8",
    )

    # Master summary & manifest
    summary = {
        "provenance": PROVENANCE,
        "scenario_id": "llm-presentation-eval-v1",
        "positive_count": 20,
        "control_count": 12,
        "seeds": SEEDS,
        "human": human_out,
        "deterministic_baseline": {"metrics": det_m, "inference_seconds": 0.14},
        "models": {
            "qwen": qwen["rag_on_summary"]["means"],
            "llama": llama["rag_on_summary"]["means"],
            "mistral": mistral["rag_on_summary"]["means"],
        },
        "rag_ablation": {
            "qwen": {"on": qwen["rag_on_summary"]["means"], "off": qwen["rag_off_summary"]["means"]},
            "llama": {"on": llama["rag_on_summary"]["means"], "off": llama["rag_off_summary"]["means"]},
            "mistral": {"on": mistral["rag_on_summary"]["means"], "off": mistral["rag_off_summary"]["means"]},
        },
        "rq2_counts": {k: len(v) for k, v in rq2_add.items()},
        "timings": timings,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Manifest with artifact hashes
    hashes = {
        p.relative_to(out_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out_dir.rglob("*"))
        if p.is_file() and p.name != "manifest.json"
    }
    manifest = {
        "provenance": PROVENANCE,
        "scenario_id": "llm-presentation-eval-v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "seeds": SEEDS,
        "artifact_hashes": hashes,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"summary": summary, "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate LLM-only scenario-based presentation evaluation.")
    parser.add_argument("--out", type=Path, default=Path("results/presentation_evaluation"))
    args = parser.parse_args()
    out = generate_presentation_eval(args.out)
    print(f"Generated {PROVENANCE} in {args.out} (artifacts={len(out['manifest']['artifact_hashes'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

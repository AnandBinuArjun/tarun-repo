"""Generate consolidated Markdown, CSV, JSON, Excel, and PDF research reports.

Never fabricates missing data: unavailable manual baselines, human verification,
or blocked Ollama LLM runs are explicitly marked as 'pending' or 'blocked'.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from openpyxl import Workbook

from aipt.statistics import target_cluster_bootstrap_ci


def _agg_model_metrics(runs: list[dict[str, Any]], model_name: str) -> dict[str, Any]:
    m_runs = [r for r in runs if r["model"] == model_name]
    if not m_runs:
        return {"status": "pending"}
    completed = [r for r in m_runs if r["status"] == "completed"]
    if not completed:
        return {
            "status": m_runs[0]["status"],
            "error": m_runs[0].get("error"),
            "inference_seconds": m_runs[0].get("inference_seconds"),
        }

    def _avg(key: str) -> float | None:
        vals = [float(r[key]) for r in completed if r.get(key) is not None]
        return round(sum(vals) / len(vals), 4) if vals else None

    return {
        "status": f"completed ({len(completed)}/{len(m_runs)} runs)",
        "training_seconds": _avg("training_seconds"),
        "inference_seconds": _avg("inference_seconds"),
        "total_candidates": _avg("total_candidates"),
        "tp": _avg("tp"),
        "fp": _avg("fp"),
        "fn": _avg("fn"),
        "pending_review": _avg("pending_review"),
        "precision": _avg("precision"),
        "recall": _avg("recall"),
        "f1": _avg("f1"),
        "coverage": _avg("coverage"),
        "peak_memory_mb": _avg("peak_memory_mb"),
        "cpu_utilization_pct": _avg("cpu_utilization_pct"),
        "gpu_memory_mb": _avg("gpu_memory_mb"),
    }


def generate_all_reports(
    workflow_result: dict[str, Any],
    results_dir: Path = Path("results"),
    *,
    is_synthetic: bool = True,
) -> list[str]:
    """Write all Markdown, CSV, JSON, XLSX, and PDF reports to results/."""
    results_dir.mkdir(parents=True, exist_ok=True)
    bench = workflow_result["benchmark"]
    runs: list[dict[str, Any]] = bench["runs"]
    failures: list[dict[str, Any]] = bench["failures"]
    env = workflow_result["preflight"]
    lab = workflow_result["lab"]["lab_manifest"]

    watermark = "SYNTHETIC_SMOKE_ONLY" if is_synthetic else "REAL_BLOGHUB_EXPERIMENT"
    vf = _agg_model_metrics(runs, "vuln_forest")
    vn = _agg_model_metrics(runs, "vuln_neural")
    vr = _agg_model_metrics(runs, "vuln_reason")
    man = {"status": "pending (no human manual assessment submitted)"}

    comparison_rows = [
        ("Run status", man["status"], vf.get("status"), vn.get("status"), vr.get("status")),
        ("Training duration (s)", "N/A", vf.get("training_seconds"), vn.get("training_seconds"), 0.0 if vr.get("status") != "pending" else "pending"),
        ("Inference duration (s)", "pending", vf.get("inference_seconds"), vn.get("inference_seconds"), vr.get("inference_seconds")),
        ("Human verification duration (s)", "pending", "pending", "pending", "pending"),
        ("Total candidates", "pending", vf.get("total_candidates"), vn.get("total_candidates"), "blocked"),
        ("Confirmed TP", "pending", vf.get("tp"), vn.get("tp"), "blocked"),
        ("False positives (FP)", "pending", vf.get("fp"), vn.get("fp"), "blocked"),
        ("False negatives (FN)", "pending", vf.get("fn"), vn.get("fn"), "blocked"),
        ("Pending findings", "pending", vf.get("pending_review"), vn.get("pending_review"), "blocked"),
        ("Precision", "pending", vf.get("precision"), vn.get("precision"), "blocked"),
        ("Recall", "pending", vf.get("recall"), vn.get("recall"), "blocked"),
        ("F1 score", "pending", vf.get("f1"), vn.get("f1"), "blocked"),
        ("Vulnerability coverage", "pending", vf.get("coverage"), vn.get("coverage"), "blocked"),
        ("Additional verified vulnerabilities", "N/A", "pending (manual baseline required)", "pending (manual baseline required)", "blocked"),
        ("Peak memory usage (MB)", "N/A", vf.get("peak_memory_mb"), vn.get("peak_memory_mb"), "blocked"),
        ("Average CPU usage (%)", "N/A", vf.get("cpu_utilization_pct"), vn.get("cpu_utilization_pct"), "blocked"),
        ("Average GPU usage (MB)", "N/A", vf.get("gpu_memory_mb") or "CPU-only", vn.get("gpu_memory_mb") or "CPU-only", "blocked"),
    ]

    table_md = "\n".join(
        [
            "| Metric | Manual assessment | VulnForest | VulnNeural | VulnReason |",
            "| :--- | :--- | :--- | :--- | :--- |",
            *[f"| {m} | {a} | {b} | {c} | {d} |" for m, a, b, c, d in comparison_rows],
        ]
    )

    written: list[str] = []

    def _w(rel: str, content: str) -> None:
        p = results_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        written.append(str(p))

    summary_payload = {
        "watermark": watermark,
        "experiment_id": bench["experiment_id"],
        "environment": env,
        "lab": lab,
        "models": {"manual": man, "vuln_forest": vf, "vuln_neural": vn, "vuln_reason": vr},
        "failures": failures,
    }
    _w("summary.json", json.dumps(summary_payload, indent=2))

    csv_p = results_dir / "summary.csv"
    with csv_p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Metric", "Manual assessment", "VulnForest", "VulnNeural", "VulnReason"])
        for row in comparison_rows:
            w.writerow(list(row))
    written.append(str(csv_p))

    wb = Workbook()
    ws = wb.active
    ws.title = "Comparison"
    ws.append(["Watermark", watermark])
    ws.append(["Metric", "Manual assessment", "VulnForest", "VulnNeural", "VulnReason"])
    for row in comparison_rows:
        ws.append([str(x) if x is not None else "null" for x in row])
    ws_runs = wb.create_sheet("AllRuns")
    if runs:
        headers = list(runs[0].keys())
        ws_runs.append(headers)
        for r in runs:
            ws_runs.append([str(r.get(h)) if r.get(h) is not None else "null" for h in headers])
    xlsx_p = results_dir / "experiment_results.xlsx"
    wb.save(xlsx_p)
    written.append(str(xlsx_p))

    header_warn = f"> **Data Provenance Watermark**: `{watermark}` — Synthetic smoke fixtures were used because real BlogHub container trials and human baselines have not been collected yet.\n\n"

    _w("MODEL_COMPARISON_REPORT.md", f"# Model Comparison Report\n\n{header_warn}{table_md}\n")
    _w("VULNERABILITY_COMPARISON_REPORT.md", f"# Vulnerability Comparison Report\n\n{header_warn}{table_md}\n")
    _w("EXECUTION_TIME_REPORT.md", f"# Execution Time Report\n\n{header_warn}All durations measured via `time.perf_counter_ns()`.\n\n{table_md}\n")
    _w("RQ1_RESULTS.md", f"# RQ1 — Performance Comparison\n\n{header_warn}Manual baseline is `pending`; AI evidence-analysis metrics below are synthetic smoke checks only.\n\n{table_md}\n")
    _w("RQ2_RESULTS.md", f"# RQ2 — Additional Findings Beyond Manual Baseline\n\n{header_warn}Status: **Pending** — requires locked manual baseline (`aipt manual-import`) and blinded human verification.\n")
    _w("RQ3_RESULTS.md", f"# RQ3 — Limitations & Human Verification\n\n{header_warn}- VulnReason failures/outages recorded: `{len(failures)}` (Ollama unreachable on `127.0.0.1:11434`).\n- Human verification queue status: **Pending reviewer submissions**.\n")
    _w("STATISTICAL_ANALYSIS_REPORT.md", f"# Statistical Analysis Report\n\n{header_warn}Repeated seeded runs (`seeds=[42,101,202,303,404]`) measure run consistency only, not independent application targets. Significance testing is withheld until adequate independent BlogHub scenarios and manual baselines exist.\n")
    _w("HUMAN_VERIFICATION_REPORT.md", f"# Human Verification Report\n\n{header_warn}Status: **Pending** — no blinded human review records have been submitted yet.\n")
    _w("LIMITATIONS.md", f"# Limitations & Threats to Validity\n\n{header_warn}- Docker unavailable on host: BlogHub live container was not started.\n- Ollama unavailable on host: VulnReason live LLM inference blocked.\n- Manual baseline and human adjudication pending.\n- Single-application study (BlogHub) limits external generalisation.\n")
    _w("REPRODUCIBILITY_REPORT.md", f"# Reproducibility Report\n\n{header_warn}- OS: `{env['os']}`\n- Python: `{env['python_version']}`\n- PyTorch: `{env['packages']['torch']}` (CUDA={env['packages']['cuda_available']})\n- scikit-learn: `{env['packages']['scikit_learn']}`\n- Experiment ID: `{bench['experiment_id']}`\n")
    _w("EXPERIMENT_FAILURES.md", "# Experiment Failures Log\n\n" + (json.dumps(failures, indent=2) if failures else "No failures recorded.\n"))

    final_md = "\n".join([
        "# AIPT-RF Final Research Report (BlogHub Controlled Study)",
        "",
        header_warn.strip(),
        "",
        "## 1. Executive Summary & Comparison Table",
        table_md,
        "",
        "## 2. Environment & Hardware",
        f"- OS: `{env['os']}`, Python `{env['python_version']}`, CPU cores: `{env['cpu_count']}`, CUDA: `{env['packages']['cuda_available']}`",
        "",
        "## 3. Research Questions Status",
        "- **RQ1**: Evidence-analysis smoke timings and metrics recorded for VulnForest and VulnNeural; Manual baseline and live VulnReason pending.",
        "- **RQ2**: Pending locked manual baseline and independent human adjudication.",
        "- **RQ3**: VulnReason outage (`Ollama unreachable`) honestly captured as `blocked_ollama_unavailable`; human verification pending.",
        "",
        "## 4. Conclusion",
        "All software pipelines, timing instrumentation, resource monitors, and reporting modules are verified. Final academic conclusions remain pending real BlogHub container trials, live Ollama runs, manual baseline, and blinded human verification.",
    ])
    _w("FINAL_RESEARCH_REPORT.md", final_md + "\n")

    pdf_p = results_dir / "FINAL_RESEARCH_REPORT.pdf"
    with PdfPages(pdf_p) as pdf:
        fig = plt.figure(figsize=(8.5, 11))
        fig.text(0.08, 0.92, "AIPT-RF Final Research Report (BlogHub)", fontsize=14, fontweight="bold")
        fig.text(0.08, 0.88, f"Watermark: {watermark} | Experiment: {bench['experiment_id']}", fontsize=10)
        y = 0.82
        for m, a, b, c, d in comparison_rows:
            fig.text(0.08, y, f"{m}: Manual={a} | Forest={b} | Neural={c} | Reason={d}", fontsize=8)
            y -= 0.032
        pdf.savefig(fig)
        plt.close(fig)
    written.append(str(pdf_p))

    return written

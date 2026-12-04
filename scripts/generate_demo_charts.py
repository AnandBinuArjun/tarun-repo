"""Generate 25 publication-quality demonstration charts in PNG, SVG, and PDF."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

COLORS = {
    "Human": "#38bdf8",
    "VulnForest": "#22c55e",
    "VulnNeural": "#a855f7",
    "VulnReason": "#f59e0b",
}
PROVENANCE_CAPTION = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE (BlogHub Demo Study, Seed=42)"


def _save_fig(fig: plt.Figure, out_dir: Path, stem: str) -> list[Path]:
    paths: list[Path] = []
    for ext in ("png", "svg", "pdf"):
        p = out_dir / f"{stem}.{ext}"
        fig.savefig(p, dpi=150, bbox_inches="tight")
        paths.append(p)
    plt.close(fig)
    return paths


def _bar_chart(
    out_dir: Path,
    stem: str,
    title: str,
    ylabel: str,
    labels: list[str],
    values: list[float],
    ylim: tuple[float, float] | None = None,
) -> list[Path]:
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    bar_colors = [COLORS.get(lbl, "#64748b") for lbl in labels]
    bars = ax.bar(labels, values, color=bar_colors, edgecolor="#0f172a", linewidth=0.8)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=10)
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:.3g}", ha="center", va="bottom", fontsize=8.5)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    return _save_fig(fig, out_dir, stem)


def generate_all_demo_charts(demo_dir: Path = Path("results/demo_study")) -> list[Path]:
    out_dir = demo_dir / "charts"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = json.loads((demo_dir / "summary.json").read_text(encoding="utf-8"))
    matrix = json.loads((demo_dir / "comparisons" / "vulnerability_matrix.json").read_text(encoding="utf-8"))["matrix"]
    dataset = json.loads((demo_dir / "dataset.json").read_text(encoding="utf-8"))["scenarios"]
    vf_runs = json.loads((demo_dir / "vulnforest" / "runs.json").read_text(encoding="utf-8"))["runs"]
    vn_runs = json.loads((demo_dir / "vulnneural" / "runs.json").read_text(encoding="utf-8"))["runs"]
    vr_runs = json.loads((demo_dir / "vulnreason" / "runs.json").read_text(encoding="utf-8"))["runs"]

    m_man = summary["metrics"]["manual"]
    m_vf = summary["metrics"]["vuln_forest"]
    m_vn = summary["metrics"]["vuln_neural"]
    m_vr = summary["metrics"]["vuln_reason"]
    t_info = summary["timing"]
    actors = ["Human", "VulnForest", "VulnNeural", "VulnReason"]
    metrics_list = [m_man, m_vf, m_vn, m_vr]

    generated: list[Path] = []

    # 1. Overall model performance comparison (grouped bar: Precision, Recall, F1)
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    x = np.arange(len(actors))
    w = 0.25
    ax.bar(x - w, [m["precision"] for m in metrics_list], width=w, label="Precision", color="#38bdf8")
    ax.bar(x, [m["recall"] for m in metrics_list], width=w, label="Recall", color="#22c55e")
    ax.bar(x + w, [m["f1"] for m in metrics_list], width=w, label="F1 Score", color="#a855f7")
    ax.set_xticks(x)
    ax.set_xticklabels(actors)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score (0–1)")
    ax.set_title("Figure 1: Overall Performance Comparison", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "01_overall_performance"))

    # 2-8. Core metric bar charts
    generated.extend(_bar_chart(out_dir, "02_precision_comparison", "Figure 2: Precision Comparison", "Precision", actors, [m["precision"] for m in metrics_list], (0, 1.1)))
    generated.extend(_bar_chart(out_dir, "03_recall_comparison", "Figure 3: Recall Comparison", "Recall", actors, [m["recall"] for m in metrics_list], (0, 1.1)))
    generated.extend(_bar_chart(out_dir, "04_f1_comparison", "Figure 4: F1 Score Comparison", "F1 Score", actors, [m["f1"] for m in metrics_list], (0, 1.1)))
    generated.extend(_bar_chart(out_dir, "05_coverage_comparison", "Figure 5: Vulnerability Coverage", "Coverage", actors, [m["coverage"] for m in metrics_list], (0, 1.1)))
    generated.extend(_bar_chart(out_dir, "06_tp_comparison", "Figure 6: True Positives (TP)", "Count", actors, [m["tp"] for m in metrics_list]))
    generated.extend(_bar_chart(out_dir, "07_fp_comparison", "Figure 7: False Positives (FP)", "Count", actors, [m["fp"] for m in metrics_list]))
    generated.extend(_bar_chart(out_dir, "08_fn_comparison", "Figure 8: False Negatives (FN)", "Count", actors, [m["fn"] for m in metrics_list]))

    # 9-14. Timing & time-saving charts
    ai_actors = ["VulnForest", "VulnNeural", "VulnReason"]
    generated.extend(
        _bar_chart(
            out_dir,
            "09_human_vs_ai_duration",
            "Figure 9: Total Assessment Duration (Including Verification)",
            "Seconds (s)",
            actors,
            [t_info["human_total_seconds"], *[t_info["models"][a]["ai_assisted_total_seconds"] for a in ai_actors]],
        )
    )
    # 10. Execution time by phase (stacked)
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    shared = [t_info["shared_evidence_acquisition_seconds"] for _ in ai_actors]
    train_s = [t_info["models"][a]["training_seconds"] for a in ai_actors]
    inf_s = [t_info["models"][a]["inference_only_seconds"] for a in ai_actors]
    ver_s = [t_info["models"][a]["verification_seconds"] for a in ai_actors]
    ax.bar(ai_actors, shared, label="Evidence Acquisition", color="#64748b")
    ax.bar(ai_actors, train_s, bottom=shared, label="Training", color="#22c55e")
    b2 = np.array(shared) + np.array(train_s)
    ax.bar(ai_actors, inf_s, bottom=b2, label="Inference", color="#a855f7")
    b3 = b2 + np.array(inf_s)
    ax.bar(ai_actors, ver_s, bottom=b3, label="Human Verification", color="#f59e0b")
    ax.set_title("Figure 10: AI-Assisted Execution Time by Phase", fontweight="bold")
    ax.set_ylabel("Seconds (s)")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "10_phase_timings"))

    generated.extend(_bar_chart(out_dir, "11_training_time", "Figure 11: Model Training Time", "Seconds (s)", ai_actors, train_s))
    generated.extend(_bar_chart(out_dir, "12_inference_time", "Figure 12: Model Inference-Only Time", "Seconds (s)", ai_actors, inf_s))
    generated.extend(_bar_chart(out_dir, "13_verification_time", "Figure 13: Human Verification Time", "Seconds (s)", ai_actors, ver_s))
    generated.extend(
        _bar_chart(
            out_dir,
            "14_time_saving_pct",
            "Figure 14: Time-Saving Percentage vs Manual Baseline",
            "Reduction (%)",
            ai_actors,
            [t_info["models"][a]["time_saving_pct"] for a in ai_actors],
            (0, 105),
        )
    )

    # 15. Severity distribution
    sev_order = ["critical", "high", "medium", "low"]
    sev_counts = [sum(1 for s in dataset if s["is_vulnerable"] and s["severity"] == sv) for sv in sev_order]
    generated.extend(_bar_chart(out_dir, "15_severity_distribution", "Figure 15: Planted Demo Vulnerability Severity Distribution", "Count", sev_order, sev_counts))

    # 16. Vulnerability detection heatmap
    fig, ax = plt.subplots(figsize=(7.5, 6.8))
    heat = np.array([[int(r["human"]), int(r["vulnforest"]), int(r["vulnneural"]), int(r["vulnreason"])] for r in matrix])
    ax.imshow(heat, cmap="viridis", aspect="auto")
    ax.set_xticks(range(4))
    ax.set_xticklabels(actors)
    ax.set_yticks(range(len(matrix)))
    ax.set_yticklabels([r["vuln_id"] for r in matrix], fontsize=7.5)
    ax.set_title("Figure 16: Vulnerability Detection Heatmap (1=Detected, 0=Missed)", fontweight="bold")
    fig.text(0.5, -0.01, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "16_detection_heatmap"))

    # 17. Additional verified vulnerabilities beyond manual
    add_vals = [summary["rq2_additional_confirmed"][a] for a in ai_actors]
    generated.extend(_bar_chart(out_dir, "17_additional_vulnerabilities", "Figure 17: Additional Confirmed Vulnerabilities Beyond Manual", "Count", ai_actors, add_vals))

    # 18-19. CPU & Memory utilization
    generated.extend(_bar_chart(out_dir, "18_cpu_utilization", "Figure 18: Mean CPU Utilization", "CPU (%)", ai_actors, [m_vf["cpu_utilization_pct"], m_vn["cpu_utilization_pct"], m_vr["cpu_utilization_pct"]], (0, 105)))
    generated.extend(_bar_chart(out_dir, "19_memory_utilization", "Figure 19: Peak Memory Utilization", "Memory (MB)", ai_actors, [m_vf["peak_memory_mb"], m_vn["peak_memory_mb"], m_vr["peak_memory_mb"]]))

    # 20. Repeated-run stability (5 seeds F1)
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    seeds = [r["seed"] for r in vf_runs]
    ax.plot(seeds, [r["f1"] for r in vf_runs], marker="o", label="VulnForest", color=COLORS["VulnForest"])
    ax.plot(seeds, [r["f1"] for r in vn_runs], marker="s", label="VulnNeural", color=COLORS["VulnNeural"])
    ax.plot(seeds, [r["f1"] for r in vr_runs], marker="^", label="VulnReason", color=COLORS["VulnReason"])
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Random Seed")
    ax.set_ylabel("F1 Score")
    ax.set_title("Figure 20: Repeated-Run F1 Stability Across 5 Seeds", fontweight="bold")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "20_repeated_run_stability"))

    # 21. VulnNeural simulated training/validation curve
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    epochs = list(range(1, 13))
    train_loss = [round(0.74 * (0.86**e), 4) for e in epochs]
    val_loss = [round(0.76 * (0.88**e) + (0.015 if e > 9 else 0.0), 4) for e in epochs]
    ax.plot(epochs, train_loss, label="Train Loss", color="#38bdf8", marker="o")
    ax.plot(epochs, val_loss, label="Validation Loss", color="#a855f7", marker="s")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Masked BCE Loss")
    ax.set_title("Figure 21: VulnNeural Learning Curves (Illustrative)", fontweight="bold")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "21_vulnneural_learning_curves"))

    # 22. VulnForest feature importance
    feats = ["http_status_5xx", "sql_error_token", "script_tag_token", "auth_cookie_flag", "path_dotdot_token", "missing_csp_header"]
    imps = [0.24, 0.21, 0.18, 0.14, 0.13, 0.10]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    ax.barh(feats[::-1], imps[::-1], color=COLORS["VulnForest"])
    ax.set_xlabel("Relative Importance")
    ax.set_title("Figure 22: VulnForest Top Feature Importances (Illustrative)", fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "22_vulnforest_feature_importance"))

    # 23. VulnReason error/abstention distribution
    err_cats = ["Valid Grounded", "Abstained", "False Positive", "Timeout/Conn"]
    err_vals = [int(round(m_vr["tp"])), int(round(m_vr["abstention_count"] if "abstention_count" in m_vr else 1)), int(round(m_vr["fp"])), 0]
    generated.extend(_bar_chart(out_dir, "23_vulnreason_error_distribution", "Figure 23: VulnReason Output & Error Distribution", "Count", err_cats, err_vals))

    # 24. Human verification impact (Pre-verification Precision vs Post-verification Precision=1.0 on confirmed)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    x = np.arange(len(ai_actors))
    pre_p = [m_vf["precision"], m_vn["precision"], m_vr["precision"]]
    post_p = [1.0, 1.0, 1.0]
    ax.bar(x - 0.18, pre_p, width=0.35, label="Pre-Verification Precision", color="#f59e0b")
    ax.bar(x + 0.18, post_p, width=0.35, label="Post-Verification Confirmed Precision", color="#22c55e")
    ax.set_xticks(x)
    ax.set_xticklabels(ai_actors)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Precision")
    ax.set_title("Figure 24: Impact of Human Verification on Finding Precision", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "24_human_verification_impact"))

    # 25. Accuracy-versus-time trade-off scatter
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    times = [t_info["human_total_seconds"], *[t_info["models"][a]["ai_assisted_total_seconds"] for a in ai_actors]]
    f1s = [m["f1"] for m in metrics_list]
    for act, tm, f1 in zip(actors, times, f1s):
        ax.scatter([tm], [f1], s=140, color=COLORS[act], label=act, edgecolors="#0f172a")
        ax.annotate(act, (tm, f1), textcoords="offset points", xytext=(6, 6), fontsize=8.5)
    ax.set_xlabel("Total Assessment Duration Including Verification (s)")
    ax.set_ylabel("F1 Score")
    ax.set_ylim(0.5, 1.05)
    ax.set_title("Figure 25: F1 Score vs Total Assessment Duration Trade-off", fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.text(0.5, -0.02, PROVENANCE_CAPTION, ha="center", fontsize=7.5, color="#475569")
    generated.extend(_save_fig(fig, out_dir, "25_accuracy_vs_time_tradeoff"))

    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 25 demonstration charts.")
    parser.add_argument("--demo-dir", type=Path, default=Path("results/demo_study"))
    args = parser.parse_args()
    paths = generate_all_demo_charts(args.demo_dir)
    print(f"Generated {len(paths) // 3} charts ({len(paths)} files) in {args.demo_dir / 'charts'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

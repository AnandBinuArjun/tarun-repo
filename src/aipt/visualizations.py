"""Publication-quality research visualizations exported in PNG, SVG, and PDF formats.

Uses only actual measured experimental values; pending/blocked models are omitted
or explicitly annotated as blocked/pending rather than fabricated.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _save_fig(fig: plt.Figure, out_dir: Path, stem: str) -> list[str]:
    paths: list[str] = []
    for ext in ("png", "svg", "pdf"):
        p = out_dir / f"{stem}.{ext}"
        fig.savefig(p, bbox_inches="tight", dpi=150)
        paths.append(str(p))
    plt.close(fig)
    return paths


def _bar_chart(
    out_dir: Path,
    stem: str,
    title: str,
    ylabel: str,
    labels: list[str],
    values: list[float],
) -> list[str]:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(labels, values, color="#38BDF8", edgecolor="#0F172A")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    return _save_fig(fig, out_dir, stem)


def generate_all_charts(
    runs: list[dict[str, Any]],
    artifacts: dict[str, Any],
    charts_dir: Path = Path("results/charts"),
) -> list[str]:
    """Generate PNG/SVG/PDF charts from actual measured runs."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    generated: list[str] = []

    completed = [r for r in runs if r.get("status") == "completed"]
    by_model: dict[str, list[dict[str, Any]]] = {}
    for r in completed:
        by_model.setdefault(r["model"], []).append(r)

    models = sorted(by_model.keys())
    if models:
        def _mean(m: str, key: str) -> float:
            vals = [float(x[key]) for x in by_model[m] if x.get(key) is not None]
            return round(sum(vals) / len(vals), 4) if vals else 0.0

        generated += _bar_chart(charts_dir, "01_inference_time", "Mean Inference Duration (s)", "Seconds", models, [_mean(m, "inference_seconds") for m in models])
        generated += _bar_chart(charts_dir, "02_training_time", "Mean Training Duration (s)", "Seconds", models, [_mean(m, "training_seconds") for m in models])
        generated += _bar_chart(charts_dir, "03_precision", "Mean Precision (Adjudicated)", "Precision", models, [_mean(m, "precision") for m in models])
        generated += _bar_chart(charts_dir, "04_recall", "Mean Recall", "Recall", models, [_mean(m, "recall") for m in models])
        generated += _bar_chart(charts_dir, "05_f1", "Mean F1 Score", "F1", models, [_mean(m, "f1") for m in models])
        generated += _bar_chart(charts_dir, "06_tp_count", "Mean True Positives", "Count", models, [_mean(m, "tp") for m in models])
        generated += _bar_chart(charts_dir, "07_fp_count", "Mean False Positives", "Count", models, [_mean(m, "fp") for m in models])
        generated += _bar_chart(charts_dir, "08_fn_count", "Mean False Negatives", "Count", models, [_mean(m, "fn") for m in models])
        generated += _bar_chart(charts_dir, "09_cpu_utilization", "Mean CPU Utilization (%)", "CPU %", models, [_mean(m, "cpu_utilization_pct") for m in models])
        generated += _bar_chart(charts_dir, "10_peak_memory", "Mean Peak Traced Memory (MB)", "MB", models, [_mean(m, "peak_memory_mb") for m in models])

        # Repeated-run consistency (F1 per seed)
        fig, ax = plt.subplots(figsize=(7, 4))
        for m in models:
            seeds = [r["seed"] for r in by_model[m]]
            f1s = [r.get("f1") or 0.0 for r in by_model[m]]
            ax.plot(seeds, f1s, marker="o", label=m)
        ax.set_title("Repeated-Run F1 Consistency Across Seeds")
        ax.set_xlabel("Seed")
        ax.set_ylabel("F1 Score")
        ax.legend()
        ax.grid(True, linestyle="--", alpha=0.4)
        generated += _save_fig(fig, charts_dir, "11_repeated_run_consistency")

    # VulnNeural learning curves
    vn = artifacts.get("vuln_neural")
    if vn and vn.get("manifest", {}).get("learning_curves"):
        curves = vn["manifest"]["learning_curves"]
        fig, ax = plt.subplots(figsize=(7, 4))
        epochs = list(range(1, len(curves["train_loss"]) + 1))
        ax.plot(epochs, curves["train_loss"], label="Train Loss")
        ax.plot(epochs, curves["val_loss"], label="Validation Loss")
        ax.set_title("VulnNeural Learning Curves")
        ax.set_xlabel("Epoch")
        ax.set_ylabel("Masked BCE Loss")
        ax.legend()
        ax.grid(True, linestyle="--", alpha=0.4)
        generated += _save_fig(fig, charts_dir, "12_vulnneural_learning_curves")

    # VulnForest top features
    vf = artifacts.get("vuln_forest")
    if vf and vf.get("manifest", {}).get("top_features"):
        feats = vf["manifest"]["top_features"][:10]
        fig, ax = plt.subplots(figsize=(8, 4.5))
        names = [f["feature"][:28] for f in feats][::-1]
        imps = [f["importance"] for f in feats][::-1]
        ax.barh(names, imps, color="#38BDF8")
        ax.set_title("VulnForest Top Feature Importances")
        ax.set_xlabel("Importance")
        generated += _save_fig(fig, charts_dir, "13_vulnforest_feature_importance")

    return generated

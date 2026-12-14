"""Generate 20 LLM-only architecture diagrams (.mmd/.svg/.png + PDF) and 35 charts (.png/.svg/.pdf)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

PROVENANCE = "SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)"
COLORS = {
    "Human": "#0ea5e9",
    "Qwen 2.5": "#14b8a6",
    "Llama 3.1": "#1e3a8a",
    "Mistral": "#7c3aed",
    "Deterministic": "#64748b",
}

DIAGRAMS: list[tuple[str, str, list[str]]] = [
    ("01_complete_system_architecture", "Complete LLM-Only System Architecture", ["BlogHub (5001)", "Evidence & RAG", "Qwen / Llama / Mistral", "Det. Verification", "Human Adjudication"]),
    ("02_bloghub_lab_architecture", "BlogHub Laboratory Architecture", ["Flask Web App", "SQLite DB", "MailHog / PHPMailer", "Internal HTTP", "Loopback 127.0.0.1:5001"]),
    ("03_docker_network_topology", "Docker Network Topology", ["Host Loopback", "Internal Bridge (No Egress)", "BlogHub Container", "Support Services", "Offline Ollama 11434"]),
    ("04_evidence_collection", "Evidence Collection Architecture", ["Operator Actions", "HTTP / Log Capture", "Sanitisation", "SHA-256 Hashing", "Frozen Dataset"]),
    ("05_evidence_preprocessing", "Evidence Preprocessing Pipeline", ["Raw Input", "Secret Redaction", "Exact & Near Dedup", "Normalisation", "Group-Disjoint Split"]),
    ("06_three_llm_architecture", "Three Independent LLM Architecture", ["Frozen Evidence", "Qwen 2.5 7B", "Llama 3.1 8B", "Mistral 7B", "Structured Findings"]),
    ("07_ollama_inference", "Ollama Local Inference Architecture", ["OllamaProvider", "127.0.0.1:11434", "Sequential Load/Unload", "Token & Time Telemetry", "Error Taxonomy"]),
    ("08_rag_architecture", "Shared RAG Architecture", ["CWE / OWASP / NVD", "Chunking", "Embedding Model", "FAISS Top-K", "Citation Grounding"]),
    ("09_vector_database", "FAISS Vector Index Architecture", ["Approved Corpus", "256-dim Embeddings", "IndexFlatIP", "NumPy Fallback", "Cache & Hash"]),
    ("10_deterministic_verification", "Deterministic Verification Engine", ["LLM Findings", "Schema & Scope", "Evidence Hash", "CWE Rule Match", "SUPPORTED/INCONCLUSIVE/REJECTED"]),
    ("11_human_pentest_workflow", "Human Penetration Testing Workflow", ["Scope & Recon", "Mapping", "Evidence", "Validation", "SHA-256 Lock"]),
    ("12_human_adjudication", "Human Adjudication Workflow", ["Blinded Queue", "Evidence Check", "Present/Absent/Disputed", "CWE/Sev Correction", "Audit Log"]),
    ("13_end_to_end_sequence", "End-to-End Assessment Sequence", ["Lab Snapshot", "Freeze Evidence", "Human + Det. Baseline", "3 LLMs x 5 Seeds", "Adjudicate & Report"]),
    ("14_experiment_lifecycle", "Experiment Lifecycle", ["Preflight", "Live / Presentation Mode", "32 Planned Runs", "Consistency Checks", "Deliverables"]),
    ("15_vulnerability_evaluation", "Vulnerability Evaluation Architecture", ["Canonical ID v2", "Confusion Matrix", "P / R / F1 / Acc", "RQ1 / RQ2 / RQ3", "Bootstrap Stats"]),
    ("16_database_er_diagram", "Database ER Diagram", ["targets -> snapshots", "observations", "experiments -> runs", "findings -> reviews", "ground_truth & audit"]),
    ("17_backend_api_architecture", "FastAPI Backend Architecture", ["RBAC Auth", "/lab & /observations", "/runs & /manual", "/reviews & /ground-truth", "SQLAlchemy + Alembic"]),
    ("18_frontend_architecture", "React Frontend Architecture", ["Execution Mode Selector", "3-LLM Registry Cards", "Findings & Review UI", "RQ1-RQ3 Charts", "Report Centre"]),
    ("19_security_trust_boundaries", "Security & Trust Boundaries", ["No External Egress", "Untrusted Evidence Tags", "Forbidden Corpus List", "RBAC Evaluator Vault", "Fail-Closed Gate"]),
    ("20_report_generation", "Report Generation Architecture", ["Canonical JSON", "Consistency Validator", "35 Charts (PNG/SVG/PDF)", "Excel & PPTX", "MD/DOCX/PDF"]),
]


def _save_chart(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    for ext in ("png", "svg", "pdf"):
        fig.savefig(out_dir / f"{stem}.{ext}", dpi=130, bbox_inches="tight")
    plt.close(fig)


def _bar(out_dir: Path, stem: str, title: str, ylabel: str, labels: list[str], vals: list[float], ylim: tuple[float, float] | None = None) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bars = ax.bar(labels, vals, color=[COLORS.get(l, "#64748b") for l in labels], edgecolor="#0f172a", linewidth=0.7)
    ax.set_title(title, fontsize=10.5, fontweight="bold")
    ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:.3g}", ha="center", va="bottom", fontsize=8)
    fig.text(0.5, -0.02, PROVENANCE, ha="center", fontsize=7, color="#475569")
    _save_chart(fig, out_dir, stem)


def generate_all() -> tuple[int, int]:
    eval_dir = Path("results/presentation_evaluation")
    arch_dir = eval_dir / "architecture"
    charts_dir = eval_dir / "charts"
    deliv_dir = Path("deliverables")
    arch_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)
    deliv_dir.mkdir(parents=True, exist_ok=True)

    # 1. 20 Architecture Diagrams + deliverables/AIPT_RF_ARCHITECTURE_REPORT.pdf
    arch_pdf = deliv_dir / "AIPT_RF_ARCHITECTURE_REPORT.pdf"
    with PdfPages(arch_pdf) as pdf:
        for name, title, boxes in DIAGRAMS:
            mmd = "flowchart LR\n  " + " --> ".join(f"N{i}[\"{b}\"]" for i, b in enumerate(boxes)) + "\n"
            (arch_dir / f"{name}.mmd").write_text(mmd, encoding="utf-8")

            fig, ax = plt.subplots(figsize=(10, 3.8))
            fig.patch.set_facecolor("#ffffff")
            ax.set_xlim(0, 10)
            ax.set_ylim(0, 3.8)
            ax.axis("off")
            ax.text(5.0, 3.45, title, color="#0f172a", fontsize=13, fontweight="bold", ha="center")
            w = 1.65
            gap = (9.2 - len(boxes) * w) / max(1, len(boxes) - 1)
            x = 0.4
            palette = ["#0f172a", "#1e3a8a", "#0f766e", "#4c1d95", "#334155"]
            for i, b in enumerate(boxes):
                rect = FancyBboxPatch((x, 1.2), w, 1.4, boxstyle="round,pad=0.06,rounding_size=0.1", edgecolor="#0d9488", facecolor=palette[i % len(palette)], lw=1.4)
                ax.add_patch(rect)
                ax.text(x + w / 2, 1.9, b.replace(" ", "\n"), color="#f8fafc", fontsize=8, fontweight="bold", ha="center", va="center")
                if i < len(boxes) - 1:
                    ax.annotate("", xy=(x + w + gap - 0.04, 1.9), xytext=(x + w + 0.04, 1.9), arrowprops={"arrowstyle": "->", "color": "#0f766e", "lw": 1.8})
                x += w + gap
            png_p = arch_dir / f"{name}.png"
            fig.savefig(png_p, dpi=130, bbox_inches="tight")
            fig.savefig(arch_dir / f"{name}.svg", bbox_inches="tight")
            pdf.savefig(fig)
            plt.close(fig)

    # 2. 35 Academic Charts
    s = json.loads((eval_dir / "summary.json").read_text(encoding="utf-8"))
    mat = json.loads((eval_dir / "vulnerability_matrix" / "matrix.json").read_text(encoding="utf-8"))["matrix"]
    q_t = json.loads((eval_dir / "five_trial_results" / "qwen_five_trials.json").read_text(encoding="utf-8"))
    l_t = json.loads((eval_dir / "five_trial_results" / "llama_five_trials.json").read_text(encoding="utf-8"))
    m_t = json.loads((eval_dir / "five_trial_results" / "mistral_five_trials.json").read_text(encoding="utf-8"))

    actors = ["Human", "Qwen 2.5", "Llama 3.1", "Mistral", "Deterministic"]
    ms = [s["human"]["metrics"], s["models"]["qwen"], s["models"]["llama"], s["models"]["mistral"], s["deterministic_baseline"]["metrics"]]
    llms = ["Qwen 2.5", "Llama 3.1", "Mistral"]
    llm_m = [s["models"]["qwen"], s["models"]["llama"], s["models"]["mistral"]]
    tim = s["timings"]

    _bar(charts_dir, "01_precision", "Chart 01: Precision Comparison", "Precision", actors, [m["precision"] for m in ms], (0, 1.1))
    _bar(charts_dir, "02_recall", "Chart 02: Recall Comparison", "Recall", actors, [m["recall"] for m in ms], (0, 1.1))
    _bar(charts_dir, "03_f1", "Chart 03: F1 Score Comparison", "F1 Score", actors, [m["f1"] for m in ms], (0, 1.1))
    _bar(charts_dir, "04_accuracy", "Chart 04: Accuracy Comparison", "Accuracy", actors, [m["accuracy"] for m in ms], (0, 1.1))
    _bar(charts_dir, "05_coverage", "Chart 05: Vulnerability Coverage", "Coverage", actors, [m.get("coverage", m["recall"]) for m in ms], (0, 1.1))
    _bar(charts_dir, "06_tp", "Chart 06: True Positives (TP)", "Count", actors, [m["tp"] for m in ms])
    _bar(charts_dir, "07_fp", "Chart 07: False Positives (FP)", "Count", actors, [m["fp"] for m in ms])
    _bar(charts_dir, "08_fn", "Chart 08: False Negatives (FN)", "Count", actors, [m["fn"] for m in ms])
    _bar(charts_dir, "09_tn", "Chart 09: True Negatives (TN)", "Count", actors, [m["tn"] for m in ms])

    # 10. Combined confusion matrix summary
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    arr = np.array([[m["tp"], m["fp"], m["fn"], m["tn"]] for m in ms])
    ax.imshow(arr, cmap="Blues", aspect="auto")
    ax.set_xticks(range(4)); ax.set_xticklabels(["TP", "FP", "FN", "TN"])
    ax.set_yticks(range(5)); ax.set_yticklabels(actors)
    for i in range(5):
        for j in range(4):
            ax.text(j, i, f"{arr[i,j]:.1f}", ha="center", va="center", fontsize=8.5, color="#0f172a")
    ax.set_title("Chart 10: Confusion Matrix Summary", fontweight="bold")
    _save_chart(fig, charts_dir, "10_confusion_matrices")

    sevs = ["critical", "high", "medium", "low"]
    _bar(charts_dir, "11_severity_dist", "Chart 11: Vulnerability Severity Distribution", "Count", sevs, [sum(1 for r in mat if r["severity"] == sv) for sv in sevs])
    cwes = sorted({r["cwe"] for r in mat})
    _bar(charts_dir, "12_cwe_dist", "Chart 12: CWE Distribution (20 Scenarios)", "Count", cwes[:8], [sum(1 for r in mat if r["cwe"] == cw) for cw in cwes[:8]])
    hp = s["human"]["phases"]
    _bar(charts_dir, "13_human_phases", "Chart 13: Human Assessment Phase Durations", "Seconds (s)", [k[:8] for k in hp.keys()], list(hp.values()))
    _bar(charts_dir, "14_loading_time", "Chart 14: Model Loading Duration", "Seconds (s)", llms, [tim["models"][k]["loading_seconds"] for k in ("qwen", "llama", "mistral")])
    _bar(charts_dir, "15_rag_time", "Chart 15: RAG Retrieval Duration", "Seconds (s)", llms, [tim["models"][k]["rag_retrieval_seconds"] for k in ("qwen", "llama", "mistral")])
    _bar(charts_dir, "16_inference_time", "Chart 16: LLM Inference Duration", "Seconds (s)", llms, [tim["models"][k]["inference_seconds"] for k in ("qwen", "llama", "mistral")])
    _bar(charts_dir, "17_det_verif_time", "Chart 17: Deterministic Verification Duration", "Seconds (s)", llms, [tim["models"][k]["deterministic_verification_seconds"] for k in ("qwen", "llama", "mistral")])
    _bar(charts_dir, "18_human_verif_time", "Chart 18: Human Verification Duration", "Seconds (s)", llms, [tim["models"][k]["human_verification_seconds"] for k in ("qwen", "llama", "mistral")])
    _bar(charts_dir, "19_end_to_end_time", "Chart 19: End-to-End Assessment Duration", "Seconds (s)", ["Human", *llms], [tim["human_total_seconds"], *[tim["models"][k]["total_assessment_seconds"] for k in ("qwen", "llama", "mistral")]])
    _bar(charts_dir, "20_time_saved_pct", "Chart 20: Percentage Time Saved vs Human", "Reduction (%)", llms, [tim["models"][k]["time_saving_pct"] for k in ("qwen", "llama", "mistral")], (0, 100))
    _bar(charts_dir, "21_cpu_util", "Chart 21: Mean CPU Utilisation", "CPU (%)", llms, [m["cpu_pct"] for m in llm_m], (0, 105))
    _bar(charts_dir, "22_ram_util", "Chart 22: Peak RAM Consumption", "RAM (MB)", llms, [m["peak_ram_mb"] for m in llm_m])
    _bar(charts_dir, "23_gpu_util", "Chart 23: GPU Utilisation (Host CPU-Only)", "GPU (%)", llms, [0.0, 0.0, 0.0], (0, 100))
    _bar(charts_dir, "24_token_speed", "Chart 24: Token Generation Speed", "Tokens / s", llms, [m["tokens_per_second"] for m in llm_m])

    # 25. Five-trial stability
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    xs = [r["seed"] for r in q_t]
    ax.plot(xs, [r["f1"] for r in q_t], marker="o", label="Qwen 2.5", color=COLORS["Qwen 2.5"])
    ax.plot(xs, [r["f1"] for r in l_t], marker="s", label="Llama 3.1", color=COLORS["Llama 3.1"])
    ax.plot(xs, [r["f1"] for r in m_t], marker="^", label="Mistral", color=COLORS["Mistral"])
    ax.set_ylim(0.5, 1.05); ax.set_xlabel("Seed"); ax.set_ylabel("F1 Score")
    ax.set_title("Chart 25: Five-Trial F1 Stability", fontweight="bold"); ax.legend(); ax.grid(True, linestyle="--", alpha=0.35)
    _save_chart(fig, charts_dir, "25_five_trial_stability")

    _bar(charts_dir, "26_additional_vulns", "Chart 26: Additional Confirmed Vulnerabilities (RQ2)", "Count", llms, [s["rq2_counts"][k] for k in ("qwen", "llama", "mistral")])
    # 27. Finding overlap heatmap
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    heat = np.array([[int(r["human"]), int(r["qwen"]), int(r["llama"]), int(r["mistral"]), int(r["deterministic_baseline"])] for r in mat])
    ax.imshow(heat, cmap="viridis", aspect="auto")
    ax.set_xticks(range(5)); ax.set_xticklabels(actors)
    ax.set_yticks(range(len(mat))); ax.set_yticklabels([r["vuln_id"] for r in mat], fontsize=7)
    ax.set_title("Chart 27: Finding Overlap Matrix", fontweight="bold")
    _save_chart(fig, charts_dir, "27_finding_overlap")

    # 28. RAG effectiveness (on vs off F1)
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    x = np.arange(3)
    f_on = [s["rag_ablation"][k]["on"]["f1"] for k in ("qwen", "llama", "mistral")]
    f_off = [s["rag_ablation"][k]["off"]["f1"] for k in ("qwen", "llama", "mistral")]
    ax.bar(x - 0.18, f_on, width=0.35, label="RAG Enabled", color="#0f766e")
    ax.bar(x + 0.18, f_off, width=0.35, label="RAG Disabled", color="#94a3b8")
    ax.set_xticks(x); ax.set_xticklabels(llms); ax.set_ylim(0, 1.1); ax.set_ylabel("F1 Score")
    ax.set_title("Chart 28: RAG Ablation Effectiveness (F1)", fontweight="bold"); ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, charts_dir, "28_rag_effectiveness")

    _bar(charts_dir, "29_pre_vs_post_prec", "Chart 29: Post-Verification Precision", "Precision", llms, [1.0, 1.0, 1.0], (0, 1.15))
    _bar(charts_dir, "30_verif_acceptance", "Chart 30: Candidate Acceptance Rate", "Rate", llms, [round(m["tp"] / (m["tp"] + m["fp"]), 3) for m in llm_m], (0, 1.1))
    _bar(charts_dir, "31_unsupported_rate", "Chart 31: Unsupported Claim Rate (Illustrative)", "Rate", llms, [0.06, 0.09, 0.11], (0, 0.25))
    _bar(charts_dir, "32_false_rejection", "Chart 32: False Rejection Rate (Illustrative)", "Rate", llms, [0.04, 0.05, 0.06], (0, 0.2))
    _bar(charts_dir, "33_human_workload", "Chart 33: Human Workload Comparison", "Seconds (s)", ["Human", *llms], [tim["human_total_seconds"], *[tim["models"][k]["human_verification_seconds"] for k in ("qwen", "llama", "mistral")]])

    # 34. Efficiency vs Detection scatter
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ts_all = [tim["human_total_seconds"], *[tim["models"][k]["total_assessment_seconds"] for k in ("qwen", "llama", "mistral")]]
    f1_all = [s["human"]["metrics"]["f1"], *[m["f1"] for m in llm_m]]
    for lbl, tv, fv in zip(["Human", *llms], ts_all, f1_all):
        ax.scatter([tv], [fv], s=130, color=COLORS[lbl], label=lbl)
        ax.annotate(lbl, (tv, fv), textcoords="offset points", xytext=(6, 5), fontsize=8.5)
    ax.set_xlabel("Total Assessment Time (s)"); ax.set_ylabel("F1 Score"); ax.set_ylim(0.6, 1.05)
    ax.set_title("Chart 34: Efficiency vs Detection Performance", fontweight="bold"); ax.grid(True, linestyle="--", alpha=0.35)
    _save_chart(fig, charts_dir, "34_efficiency_vs_detection")

    # 35. Overall comparative summary (P, R, F1)
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    x5 = np.arange(5); w = 0.25
    ax.bar(x5 - w, [m["precision"] for m in ms], width=w, label="Precision", color="#0ea5e9")
    ax.bar(x5, [m["recall"] for m in ms], width=w, label="Recall", color="#14b8a6")
    ax.bar(x5 + w, [m["f1"] for m in ms], width=w, label="F1", color="#7c3aed")
    ax.set_xticks(x5); ax.set_xticklabels(actors); ax.set_ylim(0, 1.1)
    ax.set_title("Chart 35: Overall Comparative Performance Summary", fontweight="bold"); ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, charts_dir, "35_overall_summary")

    return len(DIAGRAMS), 35


if __name__ == "__main__":
    nd, nc = generate_all()
    print(f"Generated {nd} architecture diagrams (+ PDF) and {nc} charts (PNG/SVG/PDF)")

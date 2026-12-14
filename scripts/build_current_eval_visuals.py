"""Generate 22 architecture diagrams (.mmd/.svg/.png/.pdf) + AIPT_RF_ARCHITECTURE.pdf
and 36 publication-quality charts (.png/.svg/.pdf) from eval-llm-20261214-v2 raw_records."""

from __future__ import annotations

import json
import textwrap
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

OUT_ROOT = Path("deliverables/current_evaluation")
RAW_SUMMARY = OUT_ROOT / "raw_records/summary.json"
DIAG_DIR = OUT_ROOT / "architecture_diagrams"
CHART_DIR = OUT_ROOT / "charts"

COLORS = {
    "human": "#0f172a",
    "qwen": "#0f766e",
    "llama": "#7c3aed",
    "mistral": "#d97706",
    "det": "#64748b",
}

DIAGRAM_SPECS = [
    ("01_overall_aipt_rf_architecture", "Overall AIPT-RF Architecture", ["BlogHub Lab\n(127.0.0.1:5001)", "Evidence Ingest &\nSanitisation", "Frozen Dataset &\nShared RAG", "3 Local LLMs\n(Qwen/Llama/Mistral)", "Deterministic Verif.\n(v1.0.0)", "Human Adjudication\n& Evaluation"]),
    ("02_bloghub_lab_architecture", "BlogHub Laboratory Architecture", ["Flask App\n(port 5001)", "SQLite DB\n(Snapshot)", "MailHog &\nInternal HTTP", "Static Compose\n& Runtime Gate", "Audit Log &\nKill Switch"]),
    ("03_docker_network_topology", "Docker Network Topology", ["Host Loopback\n127.0.0.1:5001", "Internal Docker\nBridge (no egress)", "BlogHub Container", "MailHog (private)", "Offline Model\nWorker Plane"]),
    ("04_evidence_collection_architecture", "Evidence Collection Architecture", ["Approved Routes", "Operator Capture", "Header/Body\nSanitiser", "SHA-256 Digest\n& Metadata", "Restricted Raw\nStore"]),
    ("05_evidence_preprocessing_pipeline", "Evidence Preprocessing Pipeline", ["Raw Observation", "Schema Validation", "Secret Redaction", "Canonical Path\nNormalisation", "Frozen JSON\nManifest"]),
    ("06_three_llm_architecture", "Three-LLM Comparative Architecture", ["Frozen Evidence", "Qwen 2.5 7B\n(qwen2.5:7b)", "Llama 3.1 8B\n(llama3.1:8b)", "Mistral 7B\n(mistral:7b)", "Independent\nRaw Findings"]),
    ("07_qwen_model_integration", "Qwen 2.5 7B Integration", ["Prompt + RAG", "Ollama Adapter\n(qwen.py)", "qwen2.5:7b\n(Q4_K_M)", "JSON Schema\nValidator", "Canonical Finding"]),
    ("08_llama_model_integration", "Llama 3.1 8B Integration", ["Prompt + RAG", "Ollama Adapter\n(llama.py)", "llama3.1:8b\n(Q4_K_M)", "JSON Schema\nValidator", "Canonical Finding"]),
    ("09_mistral_model_integration", "Mistral 7B Integration", ["Prompt + RAG", "Ollama Adapter\n(mistral.py)", "mistral:7b\n(Q4_K_M)", "JSON Schema\nValidator", "Canonical Finding"]),
    ("10_ollama_inference_architecture", "Ollama Local Inference Architecture", ["Runner Orchestrator\n(Sequential)", "Loopback Check\n(127.0.0.1:11434)", "Model Load/Unload", "Eval & Token\nGeneration", "Metrics & Digest\nLogger"]),
    ("11_rag_pipeline", "Retrieval-Augmented Generation Pipeline", ["CWE/OWASP\nPublic Corpus", "Isolation Guard\n(No BlogHub Src)", "Text Chunker\n(800/120 chars)", "Top-K Retrieval", "Untrusted Ref\nDelimiter Wrap"]),
    ("12_faiss_retrieval_architecture", "FAISS Vector Retrieval Architecture", ["Corpus Chunks", "Embedding Encoder", "FAISS IndexFlatIP\n(NumPy fallback)", "Cosine Top-K", "Citation ID\nRegistry"]),
    ("13_deterministic_verification_engine", "Deterministic Verification Engine", ["Raw LLM Finding", "Schema & Scope\nRules", "Evidence & Citation\nCheck", "Dedup & CWE\nConsistency", "SUPPORTED /\nINCONCLUSIVE / REJ"]),
    ("14_human_assessment_workflow", "Human Manual Assessment Workflow", ["Scope & Plan", "Recon & Mapping", "Evidence Capture", "Manual Validation", "Lock Baseline\n(SHA-256)"]),
    ("15_human_adjudication_workflow", "Blinded Human Adjudication Workflow", ["Verification Queue", "Blinded Reviewer", "Decision:\nTP / FP / Inc", "CWE & Severity\nCorrection", "Append-Only\nReview Log"]),
    ("16_experiment_execution_sequence", "Experiment Execution Sequence", ["Preflight & Lock", "Baseline Run", "3 LLMs × 5 Seeds\n(RAG On/Off)", "Deterministic\nVerification", "Adjudication &\nMetrics"]),
    ("17_comparative_evaluation_engine", "Comparative Evaluation Engine", ["Canonical ID v2\nMatcher", "Confusion Matrix\nBuilder", "RQ1 / RQ2 / RQ3\nCalculators", "Descriptive Stats\n(Mean/IQR/Std)", "Validation Gate"]),
    ("18_database_er_diagram", "Database ER Diagram", ["experiments", "observations", "model_runs", "findings", "verification_events", "human_reviews"]),
    ("19_backend_api_architecture", "Backend API Architecture", ["FastAPI App\n(port 8000)", "Fail-Closed RBAC\n(SHA-256 Tokens)", "Routes: lab/manual/\nruns/findings", "Unified Runner", "PostgreSQL 16 /\nSQLite (Alembic)"]),
    ("20_frontend_architecture", "Frontend Dashboard Architecture", ["React + Vite\n(TypeScript)", "Typed API Client", "Lab & Mode Status", "3-LLM Registry\nCards", "Charts, Reports &\nReview UI"]),
    ("21_security_trust_boundaries", "Security and Trust Boundaries", ["Operator Zone", "Loopback API\nBoundary", "Offline Model\nWorker Zone", "Untrusted Evidence\nDelimiters", "Evaluator Vault\n(Isolated)"]),
    ("22_report_generation_pipeline", "Report Generation Pipeline", ["Validated\nraw_records/", "22 Diagrams &\n36 Charts", "15 Individual\nReports (MD/DOCX/PDF)", "Dissertation, XLSX,\nPPTX, Viva PDF", "SHA-256 Manifest\n& Index"]),
]


def _render_diagrams(eval_id: str, prov: str) -> None:
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    png_paths: list[Path] = []
    for slug, title, nodes in DIAGRAM_SPECS:
        # 1. Mermaid
        mmd_lines = ["flowchart LR"]
        for i, n in enumerate(nodes):
            label = n.replace("\n", " ")
            mmd_lines.append(f'    N{i}["{label}"]')
            if i > 0:
                mmd_lines.append(f"    N{i-1} --> N{i}")
        (DIAG_DIR / f"{slug}.mmd").write_text("\n".join(mmd_lines) + "\n", encoding="utf-8")

        # 2. Vector diagram -> SVG, PNG, PDF
        fig, ax = plt.subplots(figsize=(11.5, 4.2))
        fig.patch.set_facecolor("#ffffff")
        ax.set_xlim(0, len(nodes) * 2.2)
        ax.set_ylim(0, 3.0)
        ax.axis("off")

        ax.text(0.15, 2.68, f"{title}", fontsize=14, fontweight="bold", color="#0f172a")
        ax.text(0.15, 2.40, f"AIPT-RF LLM-Only Architecture | Eval ID: {eval_id} | {prov}", fontsize=7.5, color="#64748b")

        palette = ["#0f172a", "#0f766e", "#1e3a8a", "#7c3aed", "#b45309", "#0369a1"]
        for i, n in enumerate(nodes):
            x = 0.25 + i * 2.15
            box = mpatches.FancyBboxPatch(
                (x, 0.72), 1.68, 1.18,
                boxstyle="round,pad=0.06,rounding_size=0.12",
                facecolor="#f8fafc", edgecolor=palette[i % len(palette)], linewidth=2.0,
            )
            ax.add_patch(box)
            ax.text(x + 0.84, 1.31, n, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#0f172a")
            if i < len(nodes) - 1:
                ax.annotate(
                    "", xy=(x + 2.12, 1.31), xytext=(x + 1.72, 1.31),
                    arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.8),
                )

        ax.text(0.15, 0.22, "Models: Qwen 2.5 7B (qwen2.5:7b) | Llama 3.1 8B (llama3.1:8b) | Mistral 7B (mistral:7b) | Target: BlogHub (127.0.0.1:5001)", fontsize=7.2, color="#475569")

        plt.tight_layout(pad=0.4)
        for ext in ("svg", "png", "pdf"):
            out = DIAG_DIR / f"{slug}.{ext}"
            fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="#ffffff")
            if ext == "png":
                png_paths.append(out)
        plt.close(fig)

    # Combined AIPT_RF_ARCHITECTURE.pdf
    with PdfPages(OUT_ROOT / "AIPT_RF_ARCHITECTURE.pdf") as pdf:
        fig = plt.figure(figsize=(11.69, 8.27))
        fig.text(0.08, 0.62, "AIPT-RF — Complete Architecture Diagrams", fontsize=24, fontweight="bold", color="#0f172a")
        fig.text(0.08, 0.52, "22 LLM-Only System, BlogHub Laboratory, RAG, Deterministic Verification, and Workflow Diagrams", fontsize=12, color="#0f766e")
        fig.text(0.08, 0.42, f"Evaluation ID: {eval_id}\nProvenance: {prov}", fontsize=10, color="#475569")
        pdf.savefig(fig)
        plt.close(fig)
        for p in png_paths:
            fig = plt.figure(figsize=(11.69, 8.27))
            ax = fig.add_axes([0.04, 0.14, 0.92, 0.72])
            ax.imshow(plt.imread(p))
            ax.axis("off")
            fig.text(0.5, 0.06, f"{p.stem} | {eval_id} | {prov}", ha="center", fontsize=8, color="#64748b")
            pdf.savefig(fig)
            plt.close(fig)


def _save_chart(fig: plt.Figure, name: str, eval_id: str, prov: str) -> None:
    fig.text(0.5, 0.01, f"Eval ID: {eval_id} | {prov}", ha="center", fontsize=6.8, color="#64748b")
    fig.tight_layout(rect=[0, 0.03, 1, 0.95])
    for ext in ("png", "svg", "pdf"):
        fig.savefig(CHART_DIR / f"{name}.{ext}", dpi=180, facecolor="#ffffff")
    plt.close(fig)


def _bar(name: str, title: str, labels: list[str], vals: list[float], colors: list[str], ylabel: str, eval_id: str, prov: str, fmt: str = "{:.2f}") -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    bars = ax.bar(labels, vals, color=colors, width=0.58, edgecolor="#ffffff", linewidth=1.0)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + max(max(vals), 0.01) * 0.02, fmt.format(v), ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f172a")
    ax.set_title(title, fontsize=12.5, fontweight="bold", color="#0f172a", pad=12)
    ax.set_ylabel(ylabel, fontsize=9.5, color="#334155")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines[["top", "right"]].set_visible(False)
    _save_chart(fig, name, eval_id, prov)


def _render_charts(b: dict) -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    eid = b["evaluation_id"]
    prov = b["provenance"]
    hm = b["human"]["metrics"]
    dm = b["deterministic_baseline"]["metrics"]
    ms = b["model_stats"]
    dv = b["deterministic_verification"]
    hv = b["human_adjudication"]
    rq2 = b["rq2"]
    ra = b["rag_ablation"]

    p_labels = ["Human", "Qwen 2.5 7B", "Llama 3.1 8B", "Mistral 7B", "Deterministic"]
    p_cols = [COLORS["human"], COLORS["qwen"], COLORS["llama"], COLORS["mistral"], COLORS["det"]]
    m_labels = ["Qwen 2.5 7B", "Llama 3.1 8B", "Mistral 7B"]
    m_keys = ["qwen", "llama", "mistral"]
    m_cols = [COLORS[k] for k in m_keys]

    # 1–5 Core metrics
    _bar("01_precision", "Precision Comparison (RAG-On, 5-Seed Mean)", p_labels, [hm["precision"], ms["qwen"]["precision"]["mean"], ms["llama"]["precision"]["mean"], ms["mistral"]["precision"]["mean"], dm["precision"]], p_cols, "Precision", eid, prov, "{:.3f}")
    _bar("02_recall", "Recall Comparison (RAG-On, 5-Seed Mean)", p_labels, [hm["recall"], ms["qwen"]["recall"]["mean"], ms["llama"]["recall"]["mean"], ms["mistral"]["recall"]["mean"], dm["recall"]], p_cols, "Recall", eid, prov, "{:.3f}")
    _bar("03_f1", "F1 Score Comparison (RAG-On, 5-Seed Mean)", p_labels, [hm["f1"], ms["qwen"]["f1"]["mean"], ms["llama"]["f1"]["mean"], ms["mistral"]["f1"]["mean"], dm["f1"]], p_cols, "F1 Score", eid, prov, "{:.3f}")
    _bar("04_accuracy", "Accuracy Comparison (32 Cases)", p_labels, [hm["accuracy"], ms["qwen"]["accuracy"]["mean"], ms["llama"]["accuracy"]["mean"], ms["mistral"]["accuracy"]["mean"], dm["accuracy"]], p_cols, "Accuracy", eid, prov, "{:.3f}")
    _bar("05_coverage", "Vulnerability Coverage (20 Positive Scenarios)", p_labels, [hm["coverage"], ms["qwen"]["coverage"]["mean"], ms["llama"]["coverage"]["mean"], ms["mistral"]["coverage"]["mean"], dm["coverage"]], p_cols, "Coverage", eid, prov, "{:.3f}")

    # 6. Confusion matrices (grid)
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.8))
    for ax, mk, ml in zip(axes, m_keys, m_labels):
        mat = np.array([[ms[mk]["tp"]["mean"], ms[mk]["fn"]["mean"]], [ms[mk]["fp"]["mean"], ms[mk]["tn"]["mean"]]])
        ax.imshow(mat, cmap="Blues", vmin=0, vmax=20)
        for r in range(2):
            for c in range(2):
                ax.text(c, r, f"{mat[r, c]:.1f}", ha="center", va="center", fontsize=11, fontweight="bold", color="#0f172a")
        ax.set_xticks([0, 1]); ax.set_xticklabels(["Pred +", "Pred -"])
        ax.set_yticks([0, 1]); ax.set_yticklabels(["Actual +", "Actual -"])
        ax.set_title(ml, fontweight="bold")
    fig.suptitle("Mean Confusion Matrices Across 5 Trials (RAG-On)", fontsize=12.5, fontweight="bold")
    _save_chart(fig, "06_confusion_matrices", eid, prov)

    # 7–10 TP/FP/FN/TN
    _bar("07_true_positives", "True Positives (out of 20)", p_labels, [hm["tp"], ms["qwen"]["tp"]["mean"], ms["llama"]["tp"]["mean"], ms["mistral"]["tp"]["mean"], dm["tp"]], p_cols, "TP Count", eid, prov, "{:.1f}")
    _bar("08_false_positives", "False Positives (out of 12 controls)", p_labels, [hm["fp"], ms["qwen"]["fp"]["mean"], ms["llama"]["fp"]["mean"], ms["mistral"]["fp"]["mean"], dm["fp"]], p_cols, "FP Count", eid, prov, "{:.1f}")
    _bar("09_false_negatives", "False Negatives (out of 20)", p_labels, [hm["fn"], ms["qwen"]["fn"]["mean"], ms["llama"]["fn"]["mean"], ms["mistral"]["fn"]["mean"], dm["fn"]], p_cols, "FN Count", eid, prov, "{:.1f}")
    _bar("10_true_negatives", "True Negatives (out of 12 controls)", p_labels, [hm["tn"], ms["qwen"]["tn"]["mean"], ms["llama"]["tn"]["mean"], ms["mistral"]["tn"]["mean"], dm["tn"]], p_cols, "TN Count", eid, prov, "{:.1f}")

    # 11–12 Severity & CWE distribution
    pos = [s for s in b["scenarios"] if s["ground_truth"] == "present"]
    sev_c = Counter(s["severity"] for s in pos)
    sev_order = ["critical", "high", "medium", "low"]
    _bar("11_severity_distribution", "Vulnerability Severity Distribution (20 Scenarios)", [k.title() for k in sev_order], [sev_c.get(k, 0) for k in sev_order], ["#991b1b", "#d97706", "#0369a1", "#475569"], "Count", eid, prov, "{:.0f}")
    cwe_c = Counter(s["cwe"] for s in pos).most_common(10)
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.barh([x[0] for x in cwe_c][::-1], [x[1] for x in cwe_c][::-1], color="#0f766e")
    ax.set_title("Top CWE Categories in Evaluation Universe", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Scenario Count")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    _save_chart(fig, "12_cwe_distribution", eid, prov)

    # 13–20 Timing charts
    hp = b["human"]["phases"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    pk = [k.replace("_", " ").title() for k in hp.keys()]
    ax.barh(pk[::-1], list(hp.values())[::-1], color="#0f172a")
    ax.set_title("Human Manual Assessment Phase Durations (s)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Seconds")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    _save_chart(fig, "13_human_assessment_timing", eid, prov)

    _bar("14_model_loading_timing", "Model Loading Time (Mean, s)", m_labels, [ms[k]["loading_seconds"]["mean"] for k in m_keys], m_cols, "Seconds", eid, prov)
    _bar("15_inference_timing", "Total Inference Time (Mean, s)", m_labels, [ms[k]["inference_seconds"]["mean"] for k in m_keys], m_cols, "Seconds", eid, prov)
    _bar("16_rag_retrieval_timing", "RAG Retrieval Latency (Mean, s)", m_labels, [ms[k]["rag_retrieval_seconds"]["mean"] for k in m_keys], m_cols, "Seconds", eid, prov, "{:.3f}")
    _bar("17_deterministic_verification_timing", "Deterministic Verification Time (Mean, s)", m_labels, [ms[k]["deterministic_verification_seconds"]["mean"] for k in m_keys], m_cols, "Seconds", eid, prov, "{:.3f}")
    _bar("18_human_verification_timing", "Human Verification Overhead (Mean, s)", m_labels, [ms[k]["human_verification_seconds"]["mean"] for k in m_keys], m_cols, "Seconds", eid, prov, "{:.1f}")
    _bar("19_total_assessment_timing", "End-to-End Assessment Duration (s)", ["Human", *m_labels], [b["human"]["total_seconds"], *[ms[k]["total_seconds"]["mean"] for k in m_keys]], [COLORS["human"], *m_cols], "Seconds", eid, prov, "{:.1f}")
    _bar("20_percentage_time_saved", "Time Saved vs Human Baseline (%)", m_labels, [ms[k]["time_saving_pct"]["mean"] for k in m_keys], m_cols, "Time Saved (%)", eid, prov, "{:.1f}%")

    # 21–24 Resource charts
    _bar("21_cpu_utilisation", "Average CPU Utilisation (%)", m_labels, [ms[k]["cpu_avg_pct"]["mean"] for k in m_keys], m_cols, "CPU (%)", eid, prov, "{:.1f}%")
    _bar("22_ram_utilisation", "Peak RAM Consumption (MB)", m_labels, [ms[k]["peak_ram_mb"]["mean"] for k in m_keys], m_cols, "RAM (MB)", eid, prov, "{:.0f}")
    _bar("23_gpu_utilisation", "GPU Utilisation (Host Profile: CPU-Only)", m_labels, [0.0, 0.0, 0.0], m_cols, "GPU Util (%)", eid, prov, "{:.1f}%")
    _bar("24_token_throughput", "Token Generation Throughput (tokens/s)", m_labels, [ms[k]["tokens_per_second"]["mean"] for k in m_keys], m_cols, "Tokens / s", eid, prov, "{:.1f}")

    # 25. Five-trial variation
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    seeds = [str(s) for s in b["seeds"]]
    for mk, ml in zip(m_keys, m_labels):
        ax.plot(seeds, [r["f1"] for r in b["trials"][mk]["on"]], marker="o", lw=2.2, color=COLORS[mk], label=ml)
    ax.set_title("Five-Trial F1 Stability Across Seeds (RAG-On)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Random Seed"); ax.set_ylabel("F1 Score"); ax.set_ylim(0.7, 0.98)
    ax.grid(True, linestyle="--", alpha=0.35); ax.legend()
    _save_chart(fig, "25_five_trial_variation", eid, prov)

    # 26–27 RQ2
    _bar("26_additional_vulnerability_discovery", "RQ2: Additional Confirmed Vulnerabilities vs Human", m_labels, [rq2["per_model"][k]["additional_confirmed_count"] for k in m_keys], m_cols, "Additional TP (max 5 missed)", eid, prov, "{:.0f}")
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    x = np.arange(3)
    sh = [rq2["per_model"][k]["shared_count"] for k in m_keys]
    ex = [rq2["per_model"][k]["additional_confirmed_count"] for k in m_keys]
    ax.bar(x, sh, color="#0f172a", label="Shared with Human", width=0.55)
    ax.bar(x, ex, bottom=sh, color="#0f766e", label="AI-Only Confirmed Extra", width=0.55)
    ax.set_xticks(x); ax.set_xticklabels(m_labels); ax.set_ylabel("Confirmed Vulnerabilities")
    ax.set_title("Finding Overlap vs Human Manual Baseline", fontsize=12.5, fontweight="bold")
    ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, "27_finding_overlap", eid, prov)

    # 28. RAG ablation
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    x = np.arange(3); w = 0.34
    ax.bar(x - w/2, [ra[k]["on"]["f1"]["mean"] for k in m_keys], w, color="#0f766e", label="RAG On")
    ax.bar(x + w/2, [ra[k]["off"]["f1"]["mean"] for k in m_keys], w, color="#94a3b8", label="RAG Off")
    ax.set_xticks(x); ax.set_xticklabels(m_labels); ax.set_ylabel("Mean F1 Score"); ax.set_ylim(0.5, 1.0)
    ax.set_title("RAG Ablation Effectiveness (Mean F1)", fontsize=12.5, fontweight="bold")
    ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, "28_rag_effectiveness", eid, prov)

    # 29–32 Verification charts
    _bar("29_verification_acceptance", "Deterministic Verification Acceptance Rate", m_labels, [dv[k]["verification_acceptance_rate"] for k in m_keys], m_cols, "Rate", eid, prov, "{:.3f}")
    _bar("30_candidate_reduction", "Deterministic Candidate Reduction Rate", m_labels, [dv[k]["candidate_reduction_rate"] for k in m_keys], m_cols, "Rate", eid, prov, "{:.3f}")
    _bar("31_false_rejection", "Deterministic False Rejection Rate", m_labels, [dv[k]["false_rejection_rate"] for k in m_keys], m_cols, "Rate", eid, prov, "{:.3f}")
    _bar("32_unsupported_claims", "Unsupported Claims (5-Trial Total, RAG-On)", m_labels, [dv[k]["unsupported_claims"] for k in m_keys], m_cols, "Count", eid, prov, "{:.0f}")

    # 33–36 Workload, Efficiency, Overall, Pre vs Post Precision
    _bar("33_human_workload", "Total Human Adjudication Workload (5 Trials, s)", m_labels, [hv[k]["total_human_verification_seconds"] for k in m_keys], m_cols, "Seconds", eid, prov, "{:.0f}")

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    for mk, ml in zip(m_keys, m_labels):
        ax.scatter(ms[mk]["total_seconds"]["mean"], ms[mk]["f1"]["mean"], s=180, color=COLORS[mk], label=ml)
    ax.scatter(b["human"]["total_seconds"], hm["f1"], s=180, marker="s", color=COLORS["human"], label="Human Baseline")
    ax.set_xlabel("End-to-End Duration (s)"); ax.set_ylabel("F1 Score")
    ax.set_title("Detection Effectiveness vs End-to-End Efficiency", fontsize=12.5, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.35); ax.legend()
    _save_chart(fig, "34_detection_efficiency", eid, prov)

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = np.arange(3); w = 0.25
    ax.bar(x - w, [ms[k]["precision"]["mean"] for k in m_keys], w, color="#0f172a", label="Precision")
    ax.bar(x,     [ms[k]["recall"]["mean"] for k in m_keys], w, color="#0f766e", label="Recall")
    ax.bar(x + w, [ms[k]["f1"]["mean"] for k in m_keys], w, color="#7c3aed", label="F1")
    ax.set_xticks(x); ax.set_xticklabels(m_labels); ax.set_ylim(0.6, 1.0)
    ax.set_title("Overall Three-LLM Performance Comparison (RAG-On)", fontsize=12.5, fontweight="bold")
    ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, "35_overall_model_comparison", eid, prov)

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    x = np.arange(3); w = 0.34
    ax.bar(x - w/2, [dv[k]["precision_before_verification"] for k in m_keys], w, color="#94a3b8", label="Pre-Verification")
    ax.bar(x + w/2, [dv[k]["precision_after_verification"] for k in m_keys], w, color="#0f766e", label="Post-Verification")
    ax.set_xticks(x); ax.set_xticklabels(m_labels); ax.set_ylabel("Precision"); ax.set_ylim(0.5, 1.0)
    ax.set_title("Precision Before vs After Deterministic Verification", fontsize=12.5, fontweight="bold")
    ax.legend(); ax.grid(axis="y", linestyle="--", alpha=0.35)
    _save_chart(fig, "36_pre_vs_post_verification_precision", eid, prov)


def main() -> None:
    b = json.loads(RAW_SUMMARY.read_text(encoding="utf-8"))
    _render_diagrams(b["evaluation_id"], b["provenance"])
    _render_charts(b)
    print(f"Generated 22 architecture diagrams + 36 charts for {b['evaluation_id']}.")


if __name__ == "__main__":
    main()

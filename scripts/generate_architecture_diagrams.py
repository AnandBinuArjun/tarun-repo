"""Generate 15 architecture diagrams (Mermaid .mmd, .svg, .png) and SYSTEM_ARCHITECTURE.pdf."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

DIAGRAMS: list[tuple[str, str, list[str], str]] = [
    (
        "01_system_architecture",
        "AIPT-RF System Architecture",
        ["BlogHub Lab (127.0.0.1:5001)", "Evidence & Sanitisation", "VulnForest / VulnNeural / VulnReason", "FastAPI (127.0.0.1:8000) + PostgreSQL", "React Dashboard (127.0.0.1:5173)"],
        "flowchart TD\n  BH[BlogHub Lab 127.0.0.1:5001] --> SAN[Evidence & Sanitisation]\n  SAN --> DS[Dataset & Grouped Split]\n  DS --> VF[VulnForest]\n  DS --> VN[VulnNeural]\n  DS --> VR[VulnReason + FAISS + Ollama]\n  VF & VN & VR --> API[FastAPI 127.0.0.1:8000]\n  HUM[Human Assessor] --> API\n  API --> DB[(PostgreSQL / SQLite)]\n  API --> UI[React Dashboard 127.0.0.1:5173]\n",
    ),
    (
        "02_lab_network_topology",
        "BlogHub Laboratory Network Topology",
        ["Loopback Host 127.0.0.1:5001", "Internal Docker Network (Egress Denied)", "BlogHub Flask + SQLite", "MailHog / PHPMailer / Internal HTTP", "Offline Ollama 127.0.0.1:11434"],
        "flowchart LR\n  Host[127.0.0.1:5001] --> BH[BlogHub Flask + SQLite]\n  subgraph InternalNet[Docker Internal Network - No Egress]\n    BH --> MH[MailHog]\n    BH --> PHP[PHPMailer]\n    BH --> INT[Internal HTTP]\n  end\n  API[FastAPI 127.0.0.1:8000] --> OLL[Ollama 127.0.0.1:11434]\n",
    ),
    (
        "03_data_flow_diagram",
        "End-to-End Data Flow & Leakage Controls",
        ["Raw Observations", "Secret Redaction & Dedup", "Grouped Train/Val/Test Split", "Model Inference (Isolated)", "Evaluator Ground Truth & Review"],
        "flowchart LR\n  RAW[Raw Observations] --> RED[Secret Redaction & SHA256]\n  RED --> SPL[60/20/20 Grouped Split]\n  SPL --> MOD[Models - No Held-out Labels]\n  MOD --> REV[Blinded Human Review]\n  GT[(Evaluator Ground Truth)] --> EVAL[Canonical Evaluation]\n  REV --> EVAL\n",
    ),
    (
        "04_model_training_architecture",
        "Model Training & Calibration Pipeline",
        ["Train Partition Only", "Feature Extraction / Tokenizer", "Val Hyperparameter & Threshold Tuning", "SHA-256 Model Artifact", "Frozen Held-Out Evaluation"],
        "flowchart TD\n  TR[Train Split] --> FE[Train-only Preprocessor]\n  FE --> FIT[Model Fit]\n  VAL[Validation Split] --> CAL[Threshold Calibration]\n  FIT --> CAL\n  CAL --> ART[SHA-256 Signed Artifact]\n  TEST[Held-out Test Split] --> EV[Final Metrics]\n  ART --> EV\n",
    ),
    (
        "05_vulnforest_architecture",
        "VulnForest (Random Forest) Architecture",
        ["Sanitised Evidence Text + HTTP Features", "TF-IDF + ColumnTransformer", "Scikit-learn RandomForestClassifier", "Per-Label Probability & Abstention", "Canonical Finding + Evidence Link"],
        "flowchart LR\n  IN[Sanitised Observation] --> TF[TF-IDF + Categorical Features]\n  TF --> RF[Random Forest Ensemble]\n  RF --> TH[Validation Threshold + Abstain]\n  TH --> OUT[Canonical Findings]\n",
    ),
    (
        "06_vulnneural_architecture",
        "VulnNeural (PyTorch MLP) Architecture",
        ["Structured + Text Feature Vector", "Linear -> ReLU -> Dropout Layers", "Masked BCEWithLogitsLoss", "Early Stopping on Val Loss", "Calibrated Multi-Label Output"],
        "flowchart LR\n  IN[Feature Vector] --> L1[Linear + ReLU + Dropout]\n  L1 --> L2[Hidden Layer + Masked BCE]\n  L2 --> ES[Early Stopping on Val Loss]\n  ES --> OUT[Multi-Label Predictions]\n",
    ),
    (
        "07_vulnreason_rag_architecture",
        "VulnReason (Local LLM + RAG) Architecture",
        ["CWE Security Reference Corpus", "FAISS IndexFlatIP (NumPy Fallback)", "Untrusted Evidence Delimiter Wrapper", "Ollama Qwen2.5 7B Instruct", "Strict JSON + Citation Validator"],
        "flowchart LR\n  COR[CWE Reference Corpus] --> IDX[FAISS IndexFlatIP]\n  OBS[Untrusted Observation] --> RET[Top-K Retrieval]\n  IDX --> RET\n  RET --> PR[Prompt with Untrusted Delimiters]\n  PR --> OLL[Ollama Qwen2.5 7B]\n  OLL --> VAL[JSON & Citation Validator]\n",
    ),
    (
        "08_pentest_workflow",
        "Penetration Testing Methodology Workflow",
        ["01 Scope & 02 Recon", "03 Mapping & 04 Evidence", "05 Identification & 06 Validation", "07 Risk & 08 Verification", "09 Remediation & 10 Reporting"],
        "flowchart TD\n  P1[01 Scope & 02 Recon] --> P2[03 Mapping & 04 Evidence]\n  P2 --> P3[05 Vuln ID & 06 Validation]\n  P3 --> P4[07 Risk & 08 Independent Verification]\n  P4 --> P5[09 Remediation & 10 Final Report]\n",
    ),
    (
        "09_human_assessment_workflow",
        "Timed Human Assessment Workflow",
        ["Register Assessor & Create Session", "Start / Pause / Resume Timer", "Attach Evidence & Submit Findings", "Finish Phase Durations", "Immutable Baseline Lock (SHA-256)"],
        "flowchart LR\n  REG[Register Session] --> TMR[Start/Pause/Resume Timer]\n  TMR --> SUB[Submit Findings + Evidence]\n  SUB --> FIN[Finish & Record Phase Times]\n  FIN --> LCK[Immutable Lock + SHA-256]\n",
    ),
    (
        "10_model_evaluation_workflow",
        "Comparative Model Evaluation Workflow",
        ["Canonical Identity v2 Normalization", "Match vs Ground Truth", "Unmatched -> Pending Review", "Precision / Recall / F1 / Coverage", "RQ1 / RQ2 / RQ3 Aggregation"],
        "flowchart LR\n  PRED[Predictions] --> CAN[Canonical Identity v2]\n  CAN --> MAT[Match vs Ground Truth]\n  MAT --> UNM[Unmatched -> Pending Review]\n  MAT --> MET[Precision / Recall / F1]\n",
    ),
    (
        "11_human_verification_workflow",
        "Blinded Human Verification Workflow",
        ["Blinded Candidate Queue", "Reviewer Inspects Evidence", "Confirmed / Rejected / Disputed", "Second-Reviewer Adjudication", "Cohen's Kappa & RQ2/RQ3 Metrics"],
        "flowchart LR\n  Q[Blinded Candidate Queue] --> R1[Reviewer 1 Decision + Time]\n  R1 --> ADJ[Adjudication if Disputed]\n  ADJ --> KAP[Inter-Rater Kappa & RQ2/RQ3]\n",
    ),
    (
        "12_database_er_diagram",
        "PostgreSQL / SQLite Database ER Diagram",
        ["targets -> snapshots -> observations", "dataset_versions -> experiments -> runs", "runs -> findings <-> evidence_links", "findings -> reviews", "snapshots -> ground_truth & audit_events"],
        "erDiagram\n  TARGETS ||--o{ SNAPSHOTS : has\n  SNAPSHOTS ||--o{ OBSERVATIONS : contains\n  DATASET_VERSIONS ||--o{ EXPERIMENTS : defines\n  EXPERIMENTS ||--o{ RUNS : executes\n  RUNS ||--o{ FINDINGS : produces\n  FINDINGS ||--o{ REVIEWS : receives\n",
    ),
    (
        "13_api_architecture",
        "FastAPI Research Backend Architecture",
        ["RBAC Bearer Auth (Analyst/Reviewer/Eval)", "/observations & /lab & /models", "/experiments & /runs & /manual", "/reviews & /ground-truth (Isolated)", "SQLAlchemy ORM + Alembic Migrations"],
        "flowchart TD\n  REQ[HTTP Request + Bearer Token] --> RBAC[Role Check]\n  RBAC --> R1[/observations /lab /models]\n  RBAC --> R2[/experiments /runs /manual]\n  RBAC --> R3[/reviews /ground-truth]\n  R1 & R2 & R3 --> ORM[SQLAlchemy + Alembic]\n",
    ),
    (
        "14_deployment_architecture",
        "Isolated Laboratory Deployment Architecture",
        ["Loopback Host Firewall (No Egress)", "Docker Compose (BlogHub Internal)", "Local Python ML Worker + Ollama", "FastAPI + PostgreSQL 16", "React Vite Dashboard (127.0.0.1:5173)"],
        "flowchart TD\n  FW[Default-Deny Egress Host] --> DC[Docker BlogHub 127.0.0.1:5001]\n  FW --> PY[Python ML + Ollama 127.0.0.1:11434]\n  PY --> PG[(PostgreSQL 16)]\n  PY --> FE[React UI 127.0.0.1:5173]\n",
    ),
    (
        "15_experimental_sequence",
        "Experimental Execution Sequence Diagram",
        ["1. Preflight & Runtime Containment", "2. Freeze Observations & Split", "3. Locked Manual Baseline", "4. 5-Seed AI Trials (42..404)", "5. Blinded Review & Final Reports"],
        "sequenceDiagram\n  Operator->>Lab: Verify Containment & Snapshot\n  Operator->>Dataset: Freeze Observations & Split\n  Assessor->>API: Timed Manual Baseline + Lock\n  API->>Models: Run VulnForest, VulnNeural, VulnReason (5 seeds)\n  Reviewer->>API: Blinded Verification\n  API->>Reports: Generate RQ1, RQ2, RQ3 & Stats\n",
    ),
]


def _render_diagram(name: str, title: str, boxes: list[str], out_dir: Path) -> tuple[Path, Path]:
    fig, ax = plt.subplots(figsize=(10, 4.2))
    fig.patch.set_facecolor("#0b1120")
    ax.set_facecolor("#0b1120")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    ax.text(5.0, 3.85, title, color="#f8fafc", fontsize=14, fontweight="bold", ha="center", va="center")
    ax.text(5.0, 0.22, f"AIPT-RF Architecture Specification ({name})", color="#94a3b8", fontsize=8.5, ha="center", va="center")

    n = len(boxes)
    width = 1.65
    gap = (9.2 - n * width) / max(1, n - 1) if n > 1 else 0.0
    x = 0.4
    colors = ["#1e3a8a", "#312e81", "#4c1d95", "#1e293b", "#0f172a"]
    for i, label in enumerate(boxes):
        rect = FancyBboxPatch(
            (x, 1.35),
            width,
            1.45,
            boxstyle="round,pad=0.08,rounding_size=0.12",
            linewidth=1.5,
            edgecolor="#8b5cf6" if i % 2 else "#38bdf8",
            facecolor=colors[i % len(colors)],
        )
        ax.add_patch(rect)
        wrapped = "\n".join([label[j : j + 18] for j in range(0, len(label), 18)])
        ax.text(x + width / 2, 2.07, wrapped, color="#f8fafc", fontsize=8.5, fontweight="bold", ha="center", va="center")
        if i < n - 1:
            ax.annotate(
                "",
                xy=(x + width + gap - 0.04, 2.07),
                xytext=(x + width + 0.04, 2.07),
                arrowprops={"arrowstyle": "->", "color": "#38bdf8", "lw": 1.8},
            )
        x += width + gap

    png_p = out_dir / f"{name}.png"
    svg_p = out_dir / f"{name}.svg"
    fig.savefig(png_p, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    fig.savefig(svg_p, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return png_p, svg_p


def generate_all_architecture_diagrams(out_dir: Path = Path("results/demo_study/architecture")) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []
    pdf_path = out_dir / "SYSTEM_ARCHITECTURE.pdf"
    with PdfPages(pdf_path) as pdf:
        for name, title, boxes, mmd in DIAGRAMS:
            mmd_p = out_dir / f"{name}.mmd"
            mmd_p.write_text(mmd, encoding="utf-8")
            png_p, svg_p = _render_diagram(name, title, boxes, out_dir)
            generated.extend([mmd_p, png_p, svg_p])

            fig = plt.figure(figsize=(11.69, 8.27))
            fig.patch.set_facecolor("#0b1120")
            img = plt.imread(png_p)
            ax = fig.add_axes([0.05, 0.12, 0.9, 0.78])
            ax.imshow(img)
            ax.axis("off")
            fig.text(0.5, 0.05, f"{title} — AIPT-RF × BlogHub", color="#cbd5e1", fontsize=10, ha="center")
            pdf.savefig(fig, facecolor=fig.get_facecolor())
            plt.close(fig)
    generated.append(pdf_path)
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 15 architecture diagrams (.mmd/.svg/.png) and PDF.")
    parser.add_argument("--out", type=Path, default=Path("results/demo_study/architecture"))
    args = parser.parse_args()
    files = generate_all_architecture_diagrams(args.out)
    print(f"Generated {len(DIAGRAMS)} architecture diagrams ({len(files)} files) in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

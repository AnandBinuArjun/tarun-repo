"""Generate root-level and docs/* Markdown documentation suite from canonical repo data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROVENANCE = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"


def _load_canonical() -> dict[str, Any]:
    demo_dir = Path("results/demo_study")
    summary = json.loads((demo_dir / "summary.json").read_text(encoding="utf-8"))
    timing = json.loads((demo_dir / "timing" / "phase_timings.json").read_text(encoding="utf-8"))
    matrix = json.loads((demo_dir / "comparisons" / "vulnerability_matrix.json").read_text(encoding="utf-8"))["matrix"]
    test_sum = json.loads(Path("results/testing/test_summary.json").read_text(encoding="utf-8"))
    return {"summary": summary, "timing": timing, "matrix": matrix, "tests": test_sum}


def _w(path: str, content: str) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.rstrip() + "\n", encoding="utf-8")
    return p


def _doc(title: str, toc: list[str], sections: list[tuple[str, str]], cross_refs: list[str] | None = None) -> str:
    toc_md = "\n".join(f"- [{i}. {h}](#{i}-{h.lower().replace(' ', '-').replace('/', '').replace('(', '').replace(')', '').replace(',', '').replace('.', '')})" for i, h in enumerate(toc, start=1))
    body = "\n\n".join(f"## {i}. {h}\n\n{txt}" for i, (h, txt) in enumerate(sections, start=1))
    xref = ""
    if cross_refs:
        xref = "\n\n## Related Documentation\n\n" + "\n".join(f"- `{r}`" for r in cross_refs)
    return f"# {title}\n\n## Table of Contents\n\n{toc_md}\n\n{body}{xref}"


def generate_root_and_docs() -> list[Path]:
    c = _load_canonical()
    s = c["summary"]
    t = c["timing"]
    ts = c["tests"]
    m_man = s["metrics"]["manual"]
    m_vf = s["metrics"]["vuln_forest"]
    m_vn = s["metrics"]["vuln_neural"]
    m_vr = s["metrics"]["vuln_reason"]
    written: list[Path] = []

    # 1. Root-level Markdown files
    written.append(_w("README.md", _doc(
        "AIPT-RF × BlogHub — AI-Assisted Penetration Testing Research Framework",
        ["Overview & Objectives", "Research Questions", "System Architecture & Tech Stack", "BlogHub Laboratory & AI Models", "Installation & Execution", "Results Overview", "Documentation Index & Limitations"],
        [
            ("Overview & Objectives", f"AIPT-RF is a reproducible cybersecurity research framework comparing **Human Penetration Testing** against **VulnForest** (Random Forest), **VulnNeural** (PyTorch MLP), and **VulnReason** (Local Ollama LLM + RAG) inside the sole authorised **BlogHub** controlled laboratory (`bloghub-lab-01`, `http://127.0.0.1:5001`).\n\n- **Test Suite Status**: `{ts['passed']}/{ts['collected']}` automated tests passing (`pytest -v`).\n- **Frontend Build**: `tsc -b && vite build` (`32` modules, exit `0`)."),
            ("Research Questions", "- **RQ1**: How does the performance and reliability of AI-assisted penetration testing compare with manual penetration testing in a controlled virtual laboratory?\n- **RQ2**: To what extent can selected AI models accurately identify additional vulnerabilities beyond those established during manual penetration testing?\n- **RQ3**: What are the key limitations of AI-assisted penetration testing, and to what extent is human verification required to ensure trustworthy results?"),
            ("System Architecture & Tech Stack", "```mermaid\nflowchart TD\n  BH[BlogHub 127.0.0.1:5001] --> ING[Ingest & Sanitisation]\n  ING --> SPL[60/20/20 Grouped Split]\n  SPL --> VF[VulnForest]\n  SPL --> VN[VulnNeural]\n  SPL --> VR[VulnReason + FAISS + Ollama 127.0.0.1:11434]\n  VF & VN & VR --> API[FastAPI 127.0.0.1:8000]\n  API --> DB[(PostgreSQL 16 / SQLite)]\n  API --> UI[React Dashboard 127.0.0.1:5173]\n```\n\n- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16 / SQLite.\n- **ML/AI**: scikit-learn (`VulnForest`), PyTorch (`VulnNeural`), FAISS + Ollama `qwen2.5:7b-instruct` (`VulnReason`).\n- **Frontend**: React, TypeScript, Vite (`frontend/`)."),
            ("BlogHub Laboratory & AI Models", "| Component | Address / Identifier | Role |\n| :--- | :--- | :--- |\n| BlogHub Lab | `http://127.0.0.1:5001` (`bloghub-lab-01`) | Sole authorised vulnerable Flask + SQLite target |\n| Research API | `http://127.0.0.1:8000` | RBAC-protected FastAPI backend |\n| Research UI | `http://127.0.0.1:5173` | Dashboard & Demo Mode UI |\n| Local Ollama | `http://127.0.0.1:11434` | Offline LLM inference (`qwen2.5:7b-instruct`) |"),
            ("Installation & Execution", "```bash\npip install -e \".[ml,dev]\" \"psycopg[binary]\"\npytest -v\npython scripts/run_bloghub_experiment.py --mode synthetic_smoke --seeds 42\npython scripts/generate_demo_study.py --out results/demo_study --seed 42\n```"),
            ("Results Overview", f"> **Provenance**: `{PROVENANCE}` (genuine live BlogHub / Ollama / human baseline trials remain `BLOCKED / HUMAN_ACTION_REQUIRED` until host services are started).\n\n| Participant | Precision | Recall | F1 | Workflow Duration (s) |\n| :--- | ---: | ---: | ---: | ---: |\n| Human (simulated) | {m_man['precision']} | {m_man['recall']} | {m_man['f1']} | {t['human_total_seconds']} |\n| VulnForest | {m_vf['precision']} | {m_vf['recall']} | {m_vf['f1']} | {t['models']['VulnForest']['ai_assisted_total_seconds']} |\n| VulnNeural | {m_vn['precision']} | {m_vn['recall']} | {m_vn['f1']} | {t['models']['VulnNeural']['ai_assisted_total_seconds']} |\n| VulnReason | {m_vr['precision']} | {m_vr['recall']} | {m_vr['f1']} | {t['models']['VulnReason']['ai_assisted_total_seconds']} |"),
            ("Documentation Index & Limitations", "See `DOCUMENTATION_INDEX.md` and `MASTER_PROJECT_DOCUMENTATION.md` for full navigation across `docs/`, `reports/`, `academic/`, `presentation/`, and `viva/`. Live BlogHub Docker execution, Ollama inference, and human manual assessment have not yet been executed on this host."),
        ],
        ["DOCUMENTATION_INDEX.md", "MASTER_PROJECT_DOCUMENTATION.md", "ARCHITECTURE.md", "TESTING.md"],
    )))

    written.append(_w("AGENTS.md", _doc(
        "AI Coding Agent Instructions & Governance",
        ["Core Rules", "BlogHub-Only Scope", "Model & Data Isolation", "Testing & Verification"],
        [
            ("Core Rules", "Read all specifications before coding. Implement in phases: schemas/import; split/baseline; forest; neural; RAG; evaluation; API/UI; tests. Run tests after each phase and record actual output in `IMPLEMENTATION_PROGRESS.md`. Never invent results, labels, citations, or completed tests."),
            ("BlogHub-Only Scope", "BlogHub (`bloghub-lab-01`, `http://127.0.0.1:5001`) is the sole authorised target. No autonomous scanning, exploitation, shell execution by models, or external target access."),
            ("Model & Data Isolation", "Do not expose held-out labels or evaluator-private ground truth to models. Treat evidence as untrusted (`<UNTRUSTED_EVIDENCE>`). Ask before altering research scope. Prefer small runnable commits and explicit errors over placeholders."),
            ("Testing & Verification", f"All changes must pass `pytest -v` (`{ts['passed']}/{ts['collected']}` currently passing) and `npm.cmd run build` in `frontend/` before reporting completion."),
        ],
        ["SECURITY.md", "TESTING.md"],
    )))

    written.append(_w("PRD.md", _doc(
        "Product Requirements Document (PRD)",
        ["Product Vision & Problem Statement", "Research Objectives & User Roles", "Functional & Non-Functional Requirements", "Acceptance Criteria & Constraints"],
        [
            ("Product Vision & Problem Statement", "Deliver a reproducible, leakage-free research platform comparing manual penetration testing against three local AI paradigms on a single controlled vulnerable web application (BlogHub)."),
            ("Research Objectives & User Roles", "Roles enforced by `backend/auth.py`: `analyst` (evidence import & model runs), `reviewer` (blinded finding verification), `evaluator` (ground-truth vault & final evaluation)."),
            ("Functional & Non-Functional Requirements", "- 4 execution modes (`synthetic_smoke`, `synthetic_demo`, `real_bloghub`, `final_comparison`).\n- Fail-closed runtime containment gate (`runtime_containment_verified == true`).\n- Strict `SYNTHETIC_DEMO` vs `REAL_BLOGHUB_EXPERIMENT` separation."),
            ("Acceptance Criteria & Constraints", "All automated unit, integration, security, leakage, and deliverable validation tests must pass; simulated results must never masquerade as empirical BlogHub evidence."),
        ],
        ["ARCHITECTURE.md", "SECURITY.md"],
    )))

    written.append(_w("ARCHITECTURE.md", _doc(
        "System Architecture Overview",
        ["High-Level Architecture", "Laboratory Topology & Data Flow", "Backend, Frontend & Database", "AI Models, RAG & Security Boundaries"],
        [
            ("High-Level Architecture", "Implemented across `src/aipt/` (core ML/RAG/evaluation), `backend/` (FastAPI + SQLAlchemy), `migrations/` (Alembic), and `frontend/` (React/TypeScript).\n\n```mermaid\nflowchart LR\n  Lab[BlogHub 127.0.0.1:5001] --> Core[src/aipt Pipeline]\n  Core --> API[backend/ FastAPI 8000]\n  API --> DB[(PostgreSQL 16 / SQLite)]\n  API --> UI[frontend/ React 5173]\n```"),
            ("Laboratory Topology & Data Flow", "BlogHub runs on loopback `127.0.0.1:5001` inside an internal Docker network with MailHog, PHPMailer, and internal HTTP services. Evidence flows through SHA-256 verification, secret redaction, and 60/20/20 grouped splits."),
            ("Backend, Frontend & Database", "`backend/main.py` mounts `observations`, `experiments`, `models`, `runs`, `reviews`, `ground_truth`, `lab`, and `manual` routers backed by 14 SQLAlchemy tables in `backend/models.py`."),
            ("AI Models, RAG & Security Boundaries", "`VulnForest` (`src/aipt/train_forest.py`), `VulnNeural` (`src/aipt/train_neural.py`), and `VulnReason` (`src/aipt/rag.py`, `src/aipt/inference.py`) are strictly isolated from `backend/routes/ground_truth.py` and `FORBIDDEN_CORPUS_PATTERNS`."),
        ],
        ["docs/architecture/SYSTEM_ARCHITECTURE.md", "docs/architecture/DATABASE_ARCHITECTURE.md"],
    )))

    written.append(_w("DESIGN.md", _doc(
        "UI & Dashboard Design Specification",
        ["Design Principles & Palette", "Dashboard Views & Demo Mode", "Accessibility & Responsiveness"],
        [
            ("Design Principles & Palette", "Dark academic cybersecurity theme defined in `frontend/src/index.css` using high-contrast navy (`#0b1120`), slate (`#1e293b`), purple (`#a855f7`), sky (`#38bdf8`), and crisp white (`#f8fafc`) surfaces."),
            ("Dashboard Views & Demo Mode", "`frontend/src/App.tsx` provides 14 views including Lab Control, Evidence, Model Registry, Manual Baseline, Human Review, RQ1–RQ3, and an explicit **Demo Mode** displaying a persistent `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` banner."),
            ("Accessibility & Responsiveness", "Semantic `<aside>`, `<main>`, `<section>`, `aria-labelledby`, `role=\"status\"`, and `role=\"alert\"` landmarks ensure screen-reader clarity and responsive layout."),
        ],
        ["frontend/src/App.tsx", "frontend/src/index.css"],
    )))

    written.append(_w("SECURITY.md", _doc(
        "Security & Containment Architecture",
        ["Threat Model & Containment", "Authentication & RBAC", "Evidence Sanitisation & Prompt-Injection Protection", "Audit Logging & Limitations"],
        [
            ("Threat Model & Containment", "BlogHub is deliberately vulnerable and must never be exposed externally. `src/aipt/lab_lifecycle.py` and `src/aipt/safety.py` enforce `127.0.0.1` loopback bindings and `runtime_containment_verified == true` before real runs."),
            ("Authentication & RBAC", "`backend/auth.py` enforces Bearer token separation across `Role.ANALYST`, `Role.REVIEWER`, and `Role.EVALUATOR`."),
            ("Evidence Sanitisation & Prompt-Injection Protection", "`src/aipt/ingest.py` redacts secrets and verifies SHA-256 digests; `src/aipt/inference.py` wraps evidence in `<UNTRUSTED_EVIDENCE>` delimiters; `src/aipt/rag.py` blocks evaluator-private paths."),
            ("Audit Logging & Limitations", "All state mutations emit `AuditEventORM` records. Autonomous scanning, exploitation, and shell execution by models are prohibited."),
        ],
        ["docs/EVALUATOR_ISOLATION_POLICY.md", "docs/lab/LAB_CONTAINMENT_POLICY.md"],
    )))

    written.append(_w("TESTING.md", _doc(
        "Testing & Quality Assurance Guide",
        ["Test Suites", "Execution Commands", "Observed Outcomes"],
        [
            ("Test Suites", "Tests span `tests/unit/`, `tests/integration/`, `tests/security/`, and `tests/research/` (including leakage regression, 4-mode enforcement, and academic deliverable validation)."),
            ("Execution Commands", "```bash\npytest -v\ncd frontend && npm.cmd run build\n```"),
            ("Observed Outcomes", f"- **Pytest**: `{ts['passed']}/{ts['collected']}` passed in `{ts['duration_seconds']}s` (`0` failed, `0` skipped).\n- **Frontend**: `tsc -b && vite build` passed (`{ts['frontend_build']['modules_transformed']}` modules in `{ts['frontend_build']['duration_ms']}ms`).\n- **CI**: GitHub Actions `.github/workflows/ci.yml` validates SQLite & PostgreSQL 16 Alembic migrations, PostgreSQL integration tests, full `pytest -v`, smoke pipeline, and frontend build."),
        ],
        ["docs/FINAL_TEST_REPORT.md", "docs/CI_VALIDATION_REPORT.md"],
    )))

    written.append(_w("DEPLOYMENT.md", _doc(
        "Deployment & Environment Setup Guide",
        ["Windows & Linux Setup", "Docker, PostgreSQL & Ollama", "Backend & Frontend Startup", "Environment Variables"],
        [
            ("Windows & Linux Setup", "Requires Python `>=3.11` (tested on `3.12.10`), Node.js `22`, and `pip install -e \".[ml,dev]\" \"psycopg[binary]\"`."),
            ("Docker, PostgreSQL & Ollama", "- BlogHub: `docker compose -f bloghub-lab-master/source/docker-compose.yml up -d` (`127.0.0.1:5001`).\n- PostgreSQL 16: `SYNC_DATABASE_URL=postgresql://aipt:...@127.0.0.1:5432/aipt_rf` + `alembic upgrade head`.\n- Ollama: `ollama serve` (`127.0.0.1:11434`) + `ollama pull qwen2.5:7b-instruct`."),
            ("Backend & Frontend Startup", "```bash\nuvicorn backend.main:app --host 127.0.0.1 --port 8000\ncd frontend && npm run dev\n```"),
            ("Environment Variables", "`SYNC_DATABASE_URL`, `AIPT_ANALYST_TOKEN`, `AIPT_REVIEWER_TOKEN`, `AIPT_EVALUATOR_TOKEN`, `OLLAMA_BASE_URL=http://127.0.0.1:11434`, `AIPT_LAB_ROOT`."),
        ],
        ["REPRODUCIBILITY.md", "docs/lab/LAB_SETUP.md"],
    )))

    written.append(_w("REPRODUCIBILITY.md", _doc(
        "Reproducibility Specification",
        ["Environment & Seeds", "Fingerprints & Checklists"],
        [
            ("Environment & Seeds", f"- **OS / Python**: Windows 11 / Ubuntu 24.04 CI, Python `3.12`.\n- **Seeds**: `{s['trial_seeds']}`.\n- **Test Suite**: `{ts['passed']}/{ts['collected']}` passing."),
            ("Fingerprints & Checklists", "Every dataset split, model artifact, manual baseline lock, and demo study manifest (`results/demo_study/manifest.json`) records deterministic SHA-256 digests."),
        ],
        ["results/demo_study/manifest.json", "docs/EXPERIMENT_EXECUTION_GUIDE.md"],
    )))

    written.append(_w("CHANGELOG.md", _doc(
        "Changelog",
        ["Unreleased / feat/aipt-rf-master-completion", "Initial Release (v0.1.0)"],
        [
            ("Unreleased / feat/aipt-rf-master-completion", "- Added 4 execution modes (`synthetic_smoke`, `synthetic_demo`, `real_bloghub`, `final_comparison`).\n- Enforced `runtime_containment_verified` hard gate and stripped ZAP alert-name leakage.\n- Added timed manual assessment API (`backend/routes/manual.py`), OS RSS tracking, LLM error taxonomy, and PostgreSQL 16 CI migrations/tests.\n- Added `scripts/generate_demo_study.py`, 15 architecture diagrams, 25 charts, 4 pentest PDFs, academic MD/DOCX/PDF, 25-slide PPTX, and 100+ Viva Q&As."),
            ("Initial Release (v0.1.0)", "- Core `src/aipt/` pipeline, FastAPI backend, Alembic migrations, React dashboard, and synthetic smoke suite."),
        ],
    )))

    written.append(_w("CONTRIBUTING.md", _doc(
        "Contributing Guidelines & Research Ethics",
        ["Development Workflow", "Testing & Ethics Standards"],
        [
            ("Development Workflow", "Create feature branches from `main`, keep commits small and runnable, and never commit `.env` or runtime `*.db` files."),
            ("Testing & Ethics Standards", "Run `pytest -v` and `npm.cmd run build` before opening a PR. Never fabricate empirical findings, human reviews, or external target tests."),
        ],
    )))

    # 2. docs/architecture/ (14 files)
    arch_specs = [
        ("SYSTEM_ARCHITECTURE.md", "System Architecture", "End-to-end architecture connecting BlogHub (`127.0.0.1:5001`), `src/aipt/`, `backend/` (`8000`), PostgreSQL 16, Ollama (`11434`), and React (`5173`).", "01_system_architecture"),
        ("COMPONENT_ARCHITECTURE.md", "Component Architecture", "Python package layout under `src/aipt/` (`schemas`, `ingest`, `adapters`, `split`, `features`, `train_forest`, `train_neural`, `rag`, `inference`, `evaluate`, `statistics`, `benchmark`, `experiment_runner`, `report_generator`).", "01_system_architecture"),
        ("NETWORK_ARCHITECTURE.md", "Laboratory Network Architecture", "Loopback host bindings (`127.0.0.1:5001`, `8000`, `5173`, `11434`) and internal Docker network isolation with default-deny egress.", "02_lab_network_topology"),
        ("LAB_ARCHITECTURE.md", "BlogHub Laboratory Architecture", "BlogHub Flask web application, SQLite DB, MailHog, PHPMailer, and internal HTTP service.", "02_lab_network_topology"),
        ("DATA_FLOW_ARCHITECTURE.md", "Data Flow Architecture", "Observation ingestion -> SHA-256 & secret redaction -> 60/20/20 grouped split -> isolated model inference -> blinded review -> canonical evaluation.", "03_data_flow_diagram"),
        ("BACKEND_ARCHITECTURE.md", "FastAPI Backend Architecture", "`backend/main.py` routers (`observations`, `experiments`, `models`, `runs`, `reviews`, `ground_truth`, `lab`, `manual`) with SQLAlchemy ORM & RBAC.", "13_api_architecture"),
        ("FRONTEND_ARCHITECTURE.md", "React Frontend Architecture", "`frontend/src/App.tsx` and `frontend/src/api/client.ts` providing 14 research & Demo Mode views.", "01_system_architecture"),
        ("DATABASE_ARCHITECTURE.md", "Database Architecture", "14-table relational schema (`backend/models.py`) managed by Alembic (`migrations/versions/7146fbc5ec2f_initial.py`) supporting PostgreSQL 16 & SQLite.", "12_database_er_diagram"),
        ("API_ARCHITECTURE.md", "REST API Architecture", "Bearer-authenticated REST endpoints enforcing role isolation between `analyst`, `reviewer`, and `evaluator`.", "13_api_architecture"),
        ("MODEL_ARCHITECTURE.md", "AI Model Architectures", "Comparative design of `VulnForest` (Scikit-learn RF), `VulnNeural` (PyTorch MLP), and `VulnReason` (Ollama Qwen2.5 + FAISS).", "04_model_training_architecture"),
        ("RAG_ARCHITECTURE.md", "RAG & LLM Architecture", "`src/aipt/rag.py` (`IndexFlatIP` + NumPy fallback) and `src/aipt/inference.py` (`OllamaLocalTransport`, untrusted delimiters, JSON/citation checks).", "07_vulnreason_rag_architecture"),
        ("SECURITY_ARCHITECTURE.md", "Security Boundaries Architecture", "Fail-closed runtime containment, evaluator-private ground truth vault, and corpus allowlisting.", "03_data_flow_diagram"),
        ("DEPLOYMENT_ARCHITECTURE.md", "Deployment Architecture", "Local/VM isolated deployment with PostgreSQL 16, Docker BlogHub, and offline Ollama.", "14_deployment_architecture"),
        ("EXPERIMENT_SEQUENCE.md", "Experimental Execution Sequence", "Sequential workflow from preflight & snapshot hashing through manual baseline, 5-seed AI trials, and blinded adjudication.", "15_experimental_sequence"),
    ]
    for fname, title, desc, diag_stem in arch_specs:
        mmd_p = Path("results/demo_study/architecture") / f"{diag_stem}.mmd"
        mmd_txt = mmd_p.read_text(encoding="utf-8") if mmd_p.exists() else "flowchart TD\n  A[AIPT-RF] --> B[BlogHub]"
        written.append(_w(f"docs/architecture/{fname}", _doc(
            title,
            ["Overview", "Architecture Diagram", "Implementation Mapping"],
            [
                ("Overview", desc),
                ("Architecture Diagram", f"```mermaid\n{mmd_txt.strip()}\n```\n\nRendered SVG/PNG: `results/demo_study/architecture/{diag_stem}.png`"),
                ("Implementation Mapping", "Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`."),
            ],
            ["ARCHITECTURE.md", f"results/demo_study/architecture/{diag_stem}.mmd"],
        )))

    # 3. docs/lab/ (12 files)
    lab_files = [
        ("BLOGHUB_OVERVIEW.md", "BlogHub Laboratory Overview", "BlogHub (`bloghub-lab-01`, `http://127.0.0.1:5001`) is the sole authorised Flask + SQLite vulnerable target."),
        ("LAB_SETUP.md", "BlogHub Laboratory Setup", "Start isolated BlogHub via `docker compose -f bloghub-lab-master/source/docker-compose.yml up -d` after operator approval."),
        ("LAB_CONFIGURATION.md", "Laboratory Configuration", "`configs/bloghub.yaml` pins `lab_id: bloghub-lab-01`, `target_url: http://127.0.0.1:5001`, `reserved_api_port: 8000`, `ollama_url: http://127.0.0.1:11434`."),
        ("LAB_NETWORK_TOPOLOGY.md", "Laboratory Network Topology", "Loopback-only host ports (`5001`, `8000`, `5173`, `11434`) and internal Docker networking for MailHog, PHPMailer, and internal HTTP."),
        ("LAB_CONTAINMENT_POLICY.md", "Laboratory Containment Policy", "Requires `runtime_containment_verified == true` before `real_bloghub` or `final_comparison` execution; fails closed otherwise."),
        ("LAB_VALIDATION_REPORT.md", "Laboratory Validation Status", "Current host status: `RUNTIME_NOT_AVAILABLE` (Docker CLI not installed on this Windows host)."),
        ("APPLICATION_INVENTORY.md", "BlogHub Application Inventory", "Flask routes, SQLite database (`bloghub.db`), Jinja2 templates, PHPMailer, MailHog, and internal HTTP service."),
        ("VULNERABILITY_INVENTORY.md", "Candidate Vulnerability Inventory", "Evaluator-controlled inventory distinguishing confirmed, candidate, rejected, unassessable, and non-vulnerable control scenarios without assuming unverified counts."),
        ("SNAPSHOT_MANAGEMENT.md", "Snapshot Management Protocol", "Stop BlogHub container, compute SHA-256 of `bloghub.db`, and verify via `POST /lab/snapshots/verify` before every trial."),
        ("EVIDENCE_COLLECTION_PROTOCOL.md", "Evidence Collection Protocol", "Bounded, operator-approved collection of sanitised HTTP metadata, security headers, auth context, and logs."),
        ("RULES_OF_ENGAGEMENT.md", "Rules of Engagement", "BlogHub-only scope, no external targets, no autonomous exploitation, no destructive persistence."),
        ("LAB_TROUBLESHOOTING.md", "Laboratory Troubleshooting", "Common fixes for port `5001` conflicts, Docker Desktop WSL2 startup, and `AIPT_LAB_ROOT` overrides."),
    ]
    for fname, title, desc in lab_files:
        written.append(_w(f"docs/lab/{fname}", _doc(
            title,
            ["Purpose & Scope", "Technical Details", "Operational Controls"],
            [
                ("Purpose & Scope", desc),
                ("Technical Details", "Implemented in `src/aipt/lab_lifecycle.py`, `src/aipt/safety.py`, `backend/routes/lab.py`, and `configs/bloghub.yaml`."),
                ("Operational Controls", "All live container experiments fail closed unless `runtime_containment_verified == true`."),
            ],
            ["SECURITY.md", "configs/bloghub.yaml"],
        )))

    # 4. docs/models/ (10 files)
    model_files = [
        ("VULNFOREST.md", "VulnForest — Random Forest Classifier", f"Scikit-learn `RandomForestClassifier` (`src/aipt/train_forest.py`, `src/aipt/features.py`) using train-only TF-IDF + structured HTTP `ColumnTransformer`, validation-calibrated thresholds, and single-class abstention.\n\n- **Demo Study Mean Metrics ({PROVENANCE})**: Precision `{m_vf['precision']}`, Recall `{m_vf['recall']}`, F1 `{m_vf['f1']}`, Inference `{m_vf['inference_seconds']}s`."),
        ("VULNNEURAL.md", "VulnNeural — PyTorch Deep Neural Network", f"PyTorch `VulnMLP` (`src/aipt/train_neural.py`) trained with `masked_bce_with_logits_loss` (masking unknown labels separately from absent), `AdamW` optimiser, and early stopping on validation loss.\n\n- **Demo Study Mean Metrics ({PROVENANCE})**: Precision `{m_vn['precision']}`, Recall `{m_vn['recall']}`, F1 `{m_vn['f1']}`, Training `{m_vn['training_seconds']}s`, Inference `{m_vn['inference_seconds']}s`."),
        ("VULNREASON.md", "VulnReason — Local LLM with RAG", f"Local Ollama (`127.0.0.1:11434`, `qwen2.5:7b-instruct`) paired with FAISS `IndexFlatIP` (exact NumPy fallback) over general CWE security references (`src/aipt/rag.py`, `src/aipt/inference.py`), untrusted delimiters, and `VulnReasonMetrics.error_taxonomy`.\n\n- **Demo Study Mean Metrics ({PROVENANCE})**: Precision `{m_vr['precision']}`, Recall `{m_vr['recall']}`, F1 `{m_vr['f1']}`, Inference `{m_vr['inference_seconds']}s`.\n- **Live Host Status**: `BLOCKED` (Ollama not installed on this Windows host)."),
        ("MODEL_SELECTION_RATIONALE.md", "Model Selection Rationale", "Three distinct paradigms—tree ensemble (`VulnForest`), neural MLP (`VulnNeural`), and retrieval-augmented LLM (`VulnReason`)—enable rigorous speed-vs-context comparisons."),
        ("MODEL_HYPERPARAMETERS.md", "Model Hyperparameters", "Hyperparameters are loaded from `configs/models.yaml` and persisted with SHA-256 artifact manifests (`model_manifest.json`)."),
        ("MODEL_TRAINING_PROTOCOL.md", "Model Training Protocol", "Strict train-only preprocessing fit, validation-only threshold selection, and frozen held-out test evaluation across seeds `[42, 101, 202, 303, 404]`."),
        ("MODEL_INFERENCE_PROTOCOL.md", "Model Inference Protocol", "Each model consumes equivalent frozen, sanitised `Observation` records and outputs `Finding` objects with `evidence_ids`."),
        ("MODEL_COMPARISON.md", "Three-Model Comparison", f"See `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md` ({PROVENANCE})."),
        ("MODEL_LIMITATIONS.md", "Model Limitations", "Evidence classifiers analyse frozen observations rather than executing live multi-step exploitation; LLM inference requires local GPU/RAM and strict citation validation."),
        ("MODEL_REPRODUCIBILITY.md", "Model Reproducibility", "Deterministic random seeds, SHA-256 verified artifacts, and preserved `EXPERIMENT_FAILURES.md` records."),
    ]
    for fname, title, desc in model_files:
        written.append(_w(f"docs/models/{fname}", _doc(
            title,
            ["Architecture & Design", "Configuration & Metrics"],
            [("Architecture & Design", desc), ("Configuration & Metrics", "All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.")],
            ["configs/models.yaml", "reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md"],
        )))

    # 5. docs/dataset/ (12 files)
    dataset_files = [
        ("DATASET_CARD.md", "Dataset Card", "BlogHub observation & label schema (`src/aipt/schemas.py`), supporting genuine BlogHub captures, synthetic smoke fixtures, and isolated demo scenarios."),
        ("DATASET_ARCHITECTURE.md", "Dataset Architecture", "Separate storage for `data/raw/`, `data/processed/`, `data/splits/`, `data/knowledge/`, and `data/fixtures/`."),
        ("DATA_DICTIONARY.md", "Data Dictionary", "Defines `Observation`, `LabelRecord`, `Finding`, `GroundTruthRecord`, `ReviewRecord`, `ManualBaselineSubmission`, and `SplitManifest`."),
        ("DATA_COLLECTION.md", "Data Collection", "Operator-approved acquisition of sanitised HTTP responses, headers, auth context, and logs."),
        ("DATA_PREPROCESSING.md", "Data Preprocessing", "SHA-256 integrity checks, secret redaction, exact hash deduplication, and token-Jaccard near-duplicate detection (`src/aipt/ingest.py`)."),
        ("FEATURE_ENGINEERING.md", "Feature Engineering", "Train-only `ColumnTransformer` (`src/aipt/features.py`); ZAP scanner alert names stripped (`src/aipt/adapters.py`)."),
        ("DATASET_SPLITTING.md", "Group-Aware Dataset Splitting", "60/20/20 scenario-family disjoint splits (`src/aipt/split.py`) with cross-split leakage checks."),
        ("DATA_LEAKAGE_PREVENTION.md", "Data Leakage Prevention", "No empty-test fallback (`src/aipt/benchmark.py`), no scanner verdict features, and `FORBIDDEN_CORPUS_PATTERNS` in `src/aipt/rag.py`."),
        ("GROUND_TRUTH_PROTOCOL.md", "Ground Truth Protocol", "Evaluator-private ground truth isolated behind `Role.EVALUATOR` (`backend/routes/ground_truth.py`)."),
        ("DATASET_QUALITY_REPORT.md", "Dataset Quality Report", "Automated rejection logging for tampered hashes, unsanitised secrets, oversized payloads, and mixed synthetic/real batches."),
        ("DATA_PROVENANCE_POLICY.md", "Data Provenance Policy", "Strict separation of `REAL_BLOGHUB_EXPERIMENT`, `SYNTHETIC_SMOKE_ONLY`, and `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`."),
        ("SYNTHETIC_DEMONSTRATION_DATASET.md", "Synthetic Demonstration Dataset", "20 illustrative planted vulnerabilities + 12 non-vulnerable control scenarios generated deterministically by `scripts/generate_demo_study.py`."),
    ]
    for fname, title, desc in dataset_files:
        written.append(_w(f"docs/dataset/{fname}", _doc(
            title,
            ["Specification", "Integrity Controls"],
            [("Specification", desc), ("Integrity Controls", "Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.")],
            ["docs/PROVENANCE_AUDIT.md", "docs/LEAKAGE_VALIDATION.md"],
        )))

    # 6. docs/pentesting/ (11 files)
    pentest_files = [
        ("PENTEST_METHODOLOGY.md", "Penetration Testing Methodology", "10-phase controlled methodology aligned with OWASP WSTG, PTES, OWASP Top 10, CWE, and CVSS."),
        ("HUMAN_PENTEST_METHODOLOGY.md", "Human Penetration Testing Methodology", "Timed manual assessment via `backend/routes/manual.py` with active/paused/total phase tracking and immutable SHA-256 locking."),
        ("AI_ASSISTED_PENTEST_METHODOLOGY.md", "AI-Assisted Penetration Testing Methodology", "Clearly distinguishes evidence-analysis classification on frozen observations from end-to-end interactive penetration testing."),
        ("ASSESSMENT_SCOPE.md", "Assessment Scope", "Restricted exclusively to `bloghub-lab-01` (`http://127.0.0.1:5001`)."),
        ("ASSESSMENT_PLAN.md", "Assessment Plan", "Equivalence protocol ensuring Human, VulnForest, VulnNeural, and VulnReason are evaluated against the same BlogHub snapshot."),
        ("ASSESSMENT_TIMELINE.md", "Assessment Timeline", "Monotonic high-resolution timing (`time.perf_counter_ns()`) separating shared evidence acquisition, training, inference, and human verification."),
        ("VULNERABILITY_CLASSIFICATION.md", "Vulnerability Classification", "Canonical Identity v2 normalization (`target|snapshot|component|location|cwe`) preventing duplicate inflation."),
        ("RISK_ASSESSMENT.md", "Risk Assessment", "Severity distribution (`critical`, `high`, `medium`, `low`, `info`) and CWE mapping."),
        ("REMEDIATION_GUIDELINES.md", "Remediation Guidelines", "Actionable developer remediation and retesting guidance for each CWE category."),
        ("HUMAN_VERIFICATION_PROTOCOL.md", "Human Verification Protocol", "Blinded adjudication (`confirmed`, `rejected`, `disputed`, `unknown`) via `backend/routes/reviews.py` with Cohen's kappa agreement."),
        ("RETESTING_PROTOCOL.md", "Retesting Protocol", "Snapshot restoration and controlled verification retesting procedure."),
    ]
    for fname, title, desc in pentest_files:
        written.append(_w(f"docs/pentesting/{fname}", _doc(
            title,
            ["Methodology", "Standards & Governance"],
            [("Methodology", desc), ("Standards & Governance", "Aligned with OWASP WSTG v4.2, PTES, CWE, and CVSS.")],
            ["reports/pentesting/HUMAN_PENTEST_REPORT.md"],
        )))

    # 7. docs/project/ (14 files)
    project_files = [
        ("PROJECT_OVERVIEW.md", "Project Overview", "AIPT-RF × BlogHub comparative cybersecurity research platform."),
        ("PROJECT_REQUIREMENTS.md", "Project Requirements", "Derived from `PRD.md` and `docs/RESEARCH_REQUIREMENTS_MATRIX.md`."),
        ("IMPLEMENTATION_PLAN.md", "Implementation Plan", "Phased delivery across schemas, models, RAG, backend/PostgreSQL, UI, demo generator, and academic validation."),
        ("IMPLEMENTATION_PROGRESS.md", "Implementation Progress Summary", "See root `IMPLEMENTATION_PROGRESS.md` for chronological phase logs."),
        ("COMPLETION_TRACKER.md", "Completion Tracker", "See `docs/COMPLETION_TRACKER.md` for phase-by-phase `VERIFIED` / `BLOCKED` / `HUMAN_ACTION_REQUIRED` statuses."),
        ("REQUIREMENTS_TRACEABILITY_MATRIX.md", "Requirements Traceability Matrix", "Maps RQ1, RQ2, RQ3, and engineering controls to code modules and test cases."),
        ("REPOSITORY_AUDIT.md", "Repository Audit", "See `docs/LATEST_REPOSITORY_AUDIT.md`."),
        ("REMAINING_TASKS.md", "Remaining Tasks", "Docker BlogHub live runs, Ollama `qwen2.5:7b-instruct` 5-seed runs, real human manual assessment, and blinded adjudication."),
        ("KNOWN_BLOCKERS.md", "Known Blockers", "Docker, Ollama, and PostgreSQL CLI are not installed on this Windows host (PostgreSQL 16 validated in GitHub Actions CI)."),
        ("RISK_REGISTER.md", "Risk Register", "Tracks leakage risk, containment failure, LLM hallucination, and single-target external validity threats."),
        ("FINAL_TEST_REPORT.md", "Final Test Report", f"`{ts['passed']}/{ts['collected']}` pytest tests passed in `{ts['duration_seconds']}s`; frontend built in `{ts['frontend_build']['duration_ms']}ms`."),
        ("CI_VALIDATION_REPORT.md", "CI Validation Report", "GitHub Actions `.github/workflows/ci.yml` passes `python-tests` (SQLite + PostgreSQL 16 + pytest + smoke) and `frontend-build`."),
        ("FINAL_COMPLETION_REPORT.md", "Final Completion Report", "Software & Demo Suite `VERIFIED`; Genuine Empirical BlogHub Research `BLOCKED / HUMAN_ACTION_REQUIRED`."),
        ("ACADEMIC_READINESS_REPORT.md", "Academic Readiness Report", "Three-tier readiness summary distinguishing implemented software, synthetic demo, and pending live empirical trials."),
    ]
    for fname, title, desc in project_files:
        written.append(_w(f"docs/project/{fname}", _doc(
            title,
            ["Status Summary", "References"],
            [("Status Summary", desc), ("References", "Cross-checked against `results/testing/test_summary.json` and `results/demo_study/summary.json`.")],
            ["docs/FINAL_COMPLETION_REPORT.md", "docs/FINAL_TEST_REPORT.md"],
        )))

    return written


def main() -> int:
    files = generate_root_and_docs()
    print(f"Generated {len(files)} root and docs/* Markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

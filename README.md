# AIPT-RF × BlogHub — AI-Assisted Penetration Testing Research Framework

## Table of Contents

- [1. Overview & Objectives](#1-overview-&-objectives)
- [2. Research Questions](#2-research-questions)
- [3. System Architecture & Tech Stack](#3-system-architecture-&-tech-stack)
- [4. BlogHub Laboratory & AI Models](#4-bloghub-laboratory-&-ai-models)
- [5. Installation & Execution](#5-installation-&-execution)
- [6. Results Overview](#6-results-overview)
- [7. Documentation Index & Limitations](#7-documentation-index-&-limitations)

## 1. Overview & Objectives

AIPT-RF is a reproducible cybersecurity research framework comparing **Human Penetration Testing** against **VulnForest** (Random Forest), **VulnNeural** (PyTorch MLP), and **VulnReason** (Local Ollama LLM + RAG) inside the sole authorised **BlogHub** controlled laboratory (`bloghub-lab-01`, `http://127.0.0.1:5001`).

- **Test Suite Status**: `65/65` automated tests passing (`pytest -v`).
- **Frontend Build**: `tsc -b && vite build` (`32` modules, exit `0`).

## 2. Research Questions

- **RQ1**: How does the performance and reliability of AI-assisted penetration testing compare with manual penetration testing in a controlled virtual laboratory?
- **RQ2**: To what extent can selected AI models accurately identify additional vulnerabilities beyond those established during manual penetration testing?
- **RQ3**: What are the key limitations of AI-assisted penetration testing, and to what extent is human verification required to ensure trustworthy results?

## 3. System Architecture & Tech Stack

```mermaid
flowchart TD
  BH[BlogHub 127.0.0.1:5001] --> ING[Ingest & Sanitisation]
  ING --> SPL[60/20/20 Grouped Split]
  SPL --> VF[VulnForest]
  SPL --> VN[VulnNeural]
  SPL --> VR[VulnReason + FAISS + Ollama 127.0.0.1:11434]
  VF & VN & VR --> API[FastAPI 127.0.0.1:8000]
  API --> DB[(PostgreSQL 16 / SQLite)]
  API --> UI[React Dashboard 127.0.0.1:5173]
```

- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16 / SQLite.
- **ML/AI**: scikit-learn (`VulnForest`), PyTorch (`VulnNeural`), FAISS + Ollama `qwen2.5:7b-instruct` (`VulnReason`).
- **Frontend**: React, TypeScript, Vite (`frontend/`).

## 4. BlogHub Laboratory & AI Models

| Component | Address / Identifier | Role |
| :--- | :--- | :--- |
| BlogHub Lab | `http://127.0.0.1:5001` (`bloghub-lab-01`) | Sole authorised vulnerable Flask + SQLite target |
| Research API | `http://127.0.0.1:8000` | RBAC-protected FastAPI backend |
| Research UI | `http://127.0.0.1:5173` | Dashboard & Demo Mode UI |
| Local Ollama | `http://127.0.0.1:11434` | Offline LLM inference (`qwen2.5:7b-instruct`) |

## 5. Installation & Execution

```bash
pip install -e ".[ml,dev]" "psycopg[binary]"
pytest -v
python scripts/run_bloghub_experiment.py --mode synthetic_smoke --seeds 42
python scripts/generate_demo_study.py --out results/demo_study --seed 42
```

## 6. Results Overview

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` (genuine live BlogHub / Ollama / human baseline trials remain `BLOCKED / HUMAN_ACTION_REQUIRED` until host services are started).

| Participant | Precision | Recall | F1 | Workflow Duration (s) |
| :--- | ---: | ---: | ---: | ---: |
| Human (simulated) | 0.9333 | 0.7 | 0.8 | 2140.0 |
| VulnForest | 0.864 | 0.76 | 0.8074 | 949.94 |
| VulnNeural | 0.8329 | 0.79 | 0.8094 | 1164.35 |
| VulnReason | 0.9344 | 0.81 | 0.8661 | 849.1 |

## 7. Documentation Index & Limitations

See `DOCUMENTATION_INDEX.md` and `MASTER_PROJECT_DOCUMENTATION.md` for full navigation across `docs/`, `reports/`, `academic/`, `presentation/`, and `viva/`. Live BlogHub Docker execution, Ollama inference, and human manual assessment have not yet been executed on this host.

## Related Documentation

- `DOCUMENTATION_INDEX.md`
- `MASTER_PROJECT_DOCUMENTATION.md`
- `ARCHITECTURE.md`
- `TESTING.md`

# AIPT-RF: An Offline, Reproducible Research Framework for Comparing Manual Security Assessment with Local LLM-Assisted Evidence Analysis

**Document Type**: MSc-Level Academic Technical & Methodology Report  
**Date**: 2026-12-14  
**Project**: AI-Assisted Penetration Testing Research Framework (AIPT-RF)  
**Target Repository**: `https://github.com/AnandBinuArjun/tarun-repo`  
**Sole Authorised Target**: BlogHub (`bloghub-lab-01`, `http://127.0.0.1:5001`)

---

## Abstract

This report documents the architecture, implementation, methodological safeguards, and evaluation artifacts of **AIPT-RF**, an offline-first research framework comparing **three local Ollama Large Language Models**—**Qwen 2.5 7B** (`qwen2.5:7b`), **Llama 3.1 8B** (`llama3.1:8b`), and **Mistral 7B** (`mistral:7b`)—with a **human manual penetration testing baseline** and a **deterministic rule-based baseline** on frozen, sanitised **BlogHub** observations. Legacy classical ML/MLP models (`VulnForest`, `VulnNeural`) were archived under `archive/legacy_ml_20261214/` in commit `070e772`. All LLM candidate findings pass through a shared **RAG knowledge layer** (`configs/rag.yaml`), a **Deterministic Verification Engine** (`RULE_VERSION = "1.0.0"`), and blinded human adjudication. Automated tests pass (`75 passed` full-suite baseline on `070e772`; `8/8 passed` targeted LLM-only & deliverable suite on `b5f9eb9`; frontend build exit `0`). Scenario-based presentation results (`results/presentation_evaluation/summary.json`) are clearly watermarked `SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`. Live empirical BlogHub/Ollama/human runs remain honestly marked `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING` (`results/live_experiments/LIVE_STATUS.json`).

---

## 1. Research Questions
- **RQ1 (Performance & Reliability)**: How do local LLM-assisted approaches (**Qwen 2.5 7B**, **Llama 3.1 8B**, **Mistral 7B**) compare with manual penetration testing in detection accuracy, reliability, coverage, and execution efficiency within BlogHub?
- **RQ2 (Additional Vulnerability Identification)**: To what extent can the three LLMs identify independently verified vulnerabilities beyond the locked manual baseline?
- **RQ3 (Limitations & Verification)**: What are the limitations of LLM-assisted assessment, and how effectively do shared RAG, deterministic verification, and human adjudication mitigate them?

---

## 2. Active Architecture
- **Models**: `src/aipt/models/{base,ollama_provider,qwen,llama,mistral,registry}.py` configured via `configs/models.yaml` (`seeds: [42, 101, 202, 303, 404]`).
- **Verification**: `src/aipt/verification/{rules,engine}.py` (`RULE_VERSION = "1.0.0"`, `SUPPORTED` / `INCONCLUSIVE` / `REJECTED`).
- **Orchestration**: `src/aipt/experiments/llm_runner.py` (32 planned runs: 3 LLMs × 5 seeds × RAG on/off + deterministic baseline + manual baseline slot).
- **Dashboard & Backend**: FastAPI + Alembic (SQLite & PostgreSQL 16 CI) + React/TypeScript (`frontend/src/App.tsx`).

---

## 3. Presentation Evaluation Results (`SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`)
Source: `results/presentation_evaluation/summary.json` (`llm-presentation-eval-v1`, 20 positive + 12 negative controls, 5 seeds).

| Participant | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Total Time (s) | RQ2 Extra |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Human Manual Baseline | 15.0 | 1.0 | 5.0 | 11.0 | 0.9375 | 0.7500 | 0.8333 | 0.8125 | 2400.00 | — |
| Deterministic Baseline | 8.0 | 4.0 | 12.0 | 8.0 | 0.6667 | 0.4000 | 0.5000 | 0.5000 | 0.14* | — |
| Qwen 2.5 7B (RAG-on) | 17.8 | 1.8 | 2.2 | 10.2 | 0.9088 | 0.8900 | 0.8987 | 0.8750 | 673.89 | 3 |
| Llama 3.1 8B (RAG-on) | 16.8 | 2.4 | 3.2 | 9.6 | 0.8774 | 0.8400 | 0.8570 | 0.8250 | 725.91 | 5 |
| Mistral 7B (RAG-on) | 15.2 | 2.8 | 4.8 | 9.2 | 0.8449 | 0.7600 | 0.8000 | 0.7625 | 762.57 | 1 |

*\*Deterministic baseline records `inference_seconds` only.*

### RAG Ablation (5-Seed Mean F1)
- **Qwen 2.5 7B**: RAG-on `0.8987` vs RAG-off `0.7743`
- **Llama 3.1 8B**: RAG-on `0.8570` vs RAG-off `0.7436`
- **Mistral 7B**: RAG-on `0.8000` vs RAG-off `0.6980`

---

## 4. Verification & Deliverables
- `deliverables/AIPT_RF_COMPLETE_ACADEMIC_REPORT.{md,docx,pdf}`
- `deliverables/AIPT_RF_ARCHITECTURE_REPORT.pdf` (20 diagrams)
- `deliverables/AIPT_RF_EXPERIMENTAL_COMPARISON.xlsx`
- `deliverables/AIPT_RF_EXECUTION_TIME_REPORT.pdf`
- `deliverables/AIPT_RF_DETERMINISTIC_VERIFICATION_REPORT.pdf`
- `deliverables/AIPT_RF_PRESENTATION.pptx`
- `deliverables/VIVA_QUESTIONS_AND_ANSWERS.pdf`
- 35 charts in `results/presentation_evaluation/charts/`
- 5 individual reports in `results/presentation_evaluation/reports/`

## 5. Honest Live Execution Blockers
Per `results/live_experiments/LIVE_STATUS.json` (`BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING`), Docker, local Ollama (`qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`), and genuine human manual/verification sessions are still required before claiming live empirical results.

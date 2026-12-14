# AIPT-RF Completion Report

- **Date**: 2026-12-14
- **Branch**: `feat/aipt-rf-master-completion`
- **Sole Authorised Target**: BlogHub (`bloghub-lab-01`, `http://127.0.0.1:5001`)
- **Live Research Status**: `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING` (`results/live_experiments/LIVE_STATUS.json`)

This document redirects to the maintained canonical reports:
- [FINAL_COMPLETION_REPORT.md](FINAL_COMPLETION_REPORT.md)
- [FINAL_TEST_REPORT.md](FINAL_TEST_REPORT.md)
- [ACADEMIC_READINESS_REPORT.md](ACADEMIC_READINESS_REPORT.md)
- [models/LLM_ONLY_OVERVIEW.md](models/LLM_ONLY_OVERVIEW.md)
- [models/MODEL_COMPARISON.md](models/MODEL_COMPARISON.md)

## Quick Summary
- **Architecture**: LLM-only (`qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`) + shared RAG + deterministic verification (`RULE_VERSION = "1.0.0"`) + deterministic baseline + human baseline. Legacy `VulnForest` / `VulnNeural` archived under `archive/legacy_ml_20261214/`.
- **Tests**: `75 passed` full-suite baseline (`070e772`); `8/8 passed` targeted LLM-only & deliverables suite (`b5f9eb9`); frontend `npm.cmd run build` exit `0`.
- **Presentation Evaluation**: `results/presentation_evaluation/summary.json` (`SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`).

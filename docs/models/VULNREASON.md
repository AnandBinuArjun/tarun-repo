# VulnReason — Local LLM with RAG

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

Local Ollama (`127.0.0.1:11434`, `qwen2.5:7b-instruct`) paired with FAISS `IndexFlatIP` (exact NumPy fallback) over general CWE security references (`src/aipt/rag.py`, `src/aipt/inference.py`), untrusted delimiters, and `VulnReasonMetrics.error_taxonomy`.

- **Demo Study Mean Metrics (SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE)**: Precision `0.9344`, Recall `0.81`, F1 `0.8661`, Inference `25.5986s`.
- **Live Host Status**: `BLOCKED` (Ollama not installed on this Windows host).

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

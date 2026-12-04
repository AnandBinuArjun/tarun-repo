# Model Selection Rationale

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

Three distinct paradigms—tree ensemble (`VulnForest`), neural MLP (`VulnNeural`), and retrieval-augmented LLM (`VulnReason`)—enable rigorous speed-vs-context comparisons.

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

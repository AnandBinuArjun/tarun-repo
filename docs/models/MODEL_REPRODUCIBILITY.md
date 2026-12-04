# Model Reproducibility

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

Deterministic random seeds, SHA-256 verified artifacts, and preserved `EXPERIMENT_FAILURES.md` records.

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

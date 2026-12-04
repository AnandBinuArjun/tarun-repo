# Model Limitations

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

Evidence classifiers analyse frozen observations rather than executing live multi-step exploitation; LLM inference requires local GPU/RAM and strict citation validation.

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

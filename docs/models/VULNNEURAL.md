# VulnNeural — PyTorch Deep Neural Network

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

PyTorch `VulnMLP` (`src/aipt/train_neural.py`) trained with `masked_bce_with_logits_loss` (masking unknown labels separately from absent), `AdamW` optimiser, and early stopping on validation loss.

- **Demo Study Mean Metrics (SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE)**: Precision `0.8329`, Recall `0.79`, F1 `0.8094`, Training `3.391s`, Inference `0.299s`.

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

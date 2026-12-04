# VulnForest — Random Forest Classifier

## Table of Contents

- [1. Architecture & Design](#1-architecture-&-design)
- [2. Configuration & Metrics](#2-configuration-&-metrics)

## 1. Architecture & Design

Scikit-learn `RandomForestClassifier` (`src/aipt/train_forest.py`, `src/aipt/features.py`) using train-only TF-IDF + structured HTTP `ColumnTransformer`, validation-calibrated thresholds, and single-class abstention.

- **Demo Study Mean Metrics (SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE)**: Precision `0.864`, Recall `0.76`, F1 `0.8074`, Inference `0.1276s`.

## 2. Configuration & Metrics

All configurations are pinned in `configs/models.yaml` and verified by `tests/unit/test_{forest,neural,rag}.py`.

## Related Documentation

- `configs/models.yaml`
- `reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md`

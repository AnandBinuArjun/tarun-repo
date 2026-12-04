# Feature Engineering

## Table of Contents

- [1. Specification](#1-specification)
- [2. Integrity Controls](#2-integrity-controls)

## 1. Specification

Train-only `ColumnTransformer` (`src/aipt/features.py`); ZAP scanner alert names stripped (`src/aipt/adapters.py`).

## 2. Integrity Controls

Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.

## Related Documentation

- `docs/PROVENANCE_AUDIT.md`
- `docs/LEAKAGE_VALIDATION.md`

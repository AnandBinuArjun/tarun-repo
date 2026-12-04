# Synthetic Demonstration Dataset

## Table of Contents

- [1. Specification](#1-specification)
- [2. Integrity Controls](#2-integrity-controls)

## 1. Specification

20 illustrative planted vulnerabilities + 12 non-vulnerable control scenarios generated deterministically by `scripts/generate_demo_study.py`.

## 2. Integrity Controls

Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.

## Related Documentation

- `docs/PROVENANCE_AUDIT.md`
- `docs/LEAKAGE_VALIDATION.md`

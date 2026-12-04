# Dataset Card

## Table of Contents

- [1. Specification](#1-specification)
- [2. Integrity Controls](#2-integrity-controls)

## 1. Specification

BlogHub observation & label schema (`src/aipt/schemas.py`), supporting genuine BlogHub captures, synthetic smoke fixtures, and isolated demo scenarios.

## 2. Integrity Controls

Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.

## Related Documentation

- `docs/PROVENANCE_AUDIT.md`
- `docs/LEAKAGE_VALIDATION.md`

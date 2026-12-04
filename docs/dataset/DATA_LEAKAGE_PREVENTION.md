# Data Leakage Prevention

## Table of Contents

- [1. Specification](#1-specification)
- [2. Integrity Controls](#2-integrity-controls)

## 1. Specification

No empty-test fallback (`src/aipt/benchmark.py`), no scanner verdict features, and `FORBIDDEN_CORPUS_PATTERNS` in `src/aipt/rag.py`.

## 2. Integrity Controls

Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.

## Related Documentation

- `docs/PROVENANCE_AUDIT.md`
- `docs/LEAKAGE_VALIDATION.md`

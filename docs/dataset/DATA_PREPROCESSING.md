# Data Preprocessing

## Table of Contents

- [1. Specification](#1-specification)
- [2. Integrity Controls](#2-integrity-controls)

## 1. Specification

SHA-256 integrity checks, secret redaction, exact hash deduplication, and token-Jaccard near-duplicate detection (`src/aipt/ingest.py`).

## 2. Integrity Controls

Verified by `tests/unit/test_ingest_split.py` and `tests/research/test_leakage_regression.py`.

## Related Documentation

- `docs/PROVENANCE_AUDIT.md`
- `docs/LEAKAGE_VALIDATION.md`

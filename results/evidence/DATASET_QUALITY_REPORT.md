# Dataset Quality Report (Task 05)

- **Mode**: `SYNTHETIC_SMOKE_ONLY` (live BlogHub collection is `BLOCKED` pending Docker).
- **Controls Verified**: schema validation, SHA-256 integrity, secret redaction, exact & token-Jaccard near-duplicate rejection, and rejection of mixed synthetic/genuine batches (`tests/unit/test_ingest_split.py`, `tests/unit/test_bloghub_migration.py`).

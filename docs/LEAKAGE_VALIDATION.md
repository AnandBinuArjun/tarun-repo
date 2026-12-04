# Leakage Validation (Phase 4)

- **Status**: `VERIFIED`
- Empty held-out test partition fallback removed in `src/aipt/benchmark.py` (`ValueError` raised).
- ZAP alert name leakage stripped in `src/aipt/adapters.py` (`observation_type="http_endpoint"`).
- `FORBIDDEN_CORPUS_PATTERNS` in `src/aipt/rag.py` blocks evaluator-private ground truth, historical BlogHub reports, `verifier.py`, and `v01`–`v10` scripts.
- Verified by `tests/research/test_leakage_regression.py` (5/5) and `tests/research/test_modes_and_demo.py` (5/5).

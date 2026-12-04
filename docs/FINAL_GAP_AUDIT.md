# Final Gap Audit (Phase 00)

**Date**: 2026-12-04  
**Branch**: `feat/aipt-rf-master-completion` (from `700c83f`)

## Identified Engineering & Methodology Gaps
1. **CI Clean-Checkout Failure (`test_bloghub_migration.py`) [CRITICAL]**:
   - `test_bloghub_lab_containment_and_snapshot_inspection` and `test_lab_status_and_snapshot_verify_api` expect `bloghub-lab-master/source/data/bloghub.db` on disk, which is gitignored (`*.db`) and absent on clean CI checkouts.
   - **Fix**: Use deterministic temporary SQLite fixtures (`tmp_path`) + schema initialization in tests and support configurable `lab_root` in `/lab/status` & `/lab/snapshots/verify` via `AIPT_LAB_ROOT`.
2. **Held-Out Test Partition Fallback Leakage (`src/aipt/benchmark.py`) [CRITICAL]**:
   - `test_obs = [...] or observations` falls back to evaluating the entire dataset (including training data) if `SplitName.TEST` is empty.
   - **Fix**: Remove fallback and raise `ValueError` if held-out test partition is empty.
3. **ZAP Scanner Alert Name Leakage (`src/aipt/adapters.py`) [HIGH]**:
   - `parse_zap_json` stored `alert.get("name")` in `structured_features["component"]`.
   - **Fix**: Replace with neutral `"http_endpoint"` so scanner verdicts never enter model inputs.
4. **Evaluator-Private RAG Exclusion (`src/aipt/rag.py`) [MEDIUM]**:
   - Add `evaluator_private` to `FORBIDDEN_CORPUS_PATTERNS`.
5. **Runtime Containment vs Static Compose String Check (`src/aipt/lab_lifecycle.py`) [HIGH]**:
   - Explicitly separate static compose config checks (`compose_loopback_bound`, `compose_internal_network`) from runtime containment verification (`runtime_containment_verified`, which requires live Docker inspection and fails closed as `False` / `BLOCKED` when Docker is unavailable).
6. **VulnReason Error Taxonomy & RAG Ablation (`src/aipt/inference.py`, `src/aipt/benchmark.py`) [HIGH]**:
   - Distinguish `service_unavailable`, `connection_failure`, `timeout`, `invalid_json`, `schema_validation_failure`, `unsupported_evidence`, `partial_inference_failure`, `successful_inference`.
7. **Process RSS Memory Measurement (`src/aipt/resource_monitor.py`) [MEDIUM]**:
   - Measure actual OS process resident memory (`rss_mb`, `peak_rss_mb`) alongside `tracemalloc`.
8. **Execution Modes A/B/C (`src/aipt/experiment_runner.py`) [HIGH]**:
   - Explicitly enforce Mode A (`SYNTHETIC_SMOKE_ONLY`), Mode B (`REAL_BLOGHUB_EVALUATION`), and Mode C (`FINAL_COMPARATIVE_EVALUATION`) preconditions.

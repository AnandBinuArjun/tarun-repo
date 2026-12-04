# Data Leakage & Methodology Audit

- **Audit Scope**: Observation ingestion, adapters, grouped train/val/test splitting, RAG corpus isolation, benchmark evaluation, and execution mode gating.
- **Status**: `VERIFIED` (all 5 regression tests in `tests/research/test_leakage_regression.py` passed).

## 1. Findings & Remediations

| Component | Audit Finding | Remediation Applied | Regression Test |
| :--- | :--- | :--- | :--- |
| `src/aipt/benchmark.py` | `test_obs = ... or observations` silently fell back to all observations (including train/val) if the held-out test partition was empty. | Removed fallback; now raises `ValueError("Held-out test partition is empty; refusing to fall back to train/validation observations")`. | `test_benchmark_fails_when_test_partition_is_empty` |
| `src/aipt/adapters.py` | `parse_zap_json` copied `alert.get("name", "http_endpoint")` into `observation_type`, leaking scanner vulnerability verdicts into model input features. | Replaced `observation_type` with `"http_endpoint"` to strip scanner alert names from observation features. | `test_zap_adapter_does_not_leak_alert_names` |
| `src/aipt/rag.py` | `FORBIDDEN_CORPUS_PATTERNS` needed explicit blocking of `evaluator_private` paths in addition to ground-truth, label, and historical report paths. | Added `"evaluator_private"` to `FORBIDDEN_CORPUS_PATTERNS`. | `test_rag_blocks_bloghub_source_and_verifies_chunks_integrity` |
| `src/aipt/experiment_runner.py` | Experiment runner needed explicit separation between `synthetic_smoke` and `real_bloghub` execution modes plus non-empty accepted observation check. | Added `mode` parameter (`"synthetic_smoke"` vs `"real_bloghub"`) enforcing real non-synthetic data and verified containment in `real_bloghub` mode, and explicit error when `obs_res.accepted` is empty. | `test_real_bloghub_mode_rejects_synthetic_data` |
| `src/aipt/inference.py` | `VulnReason` needed granular error taxonomy distinguishing timeout, service unavailable, connection failure, invalid JSON, schema failure, and unsupported evidence. | Added `VulnReasonMetrics.error_taxonomy` classification across inference outcomes. | `test_vuln_reason_error_taxonomy` |
| `src/aipt/resource_monitor.py` | Memory tracking previously lacked OS-level process RSS measurement. | Added `_get_process_rss_mb()` (`psapi.GetProcessMemoryInfo` on Windows, `resource.getrusage` on POSIX) populating `process_rss_mb` and `peak_process_rss_mb`. | `test_resource_monitor_records_os_rss` |

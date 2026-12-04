# AIPT-RF × BlogHub — Final Completion Report

- **Date**: 2026-12-04
- **Branch**: `feat/aipt-rf-master-completion`
- **Repository**: `https://github.com/AnandBinuArjun/tarun-repo`

## 1. Delivered Engineering & Methodology Upgrades
1. **Portable CI & PostgreSQL 16 Validation**:
   - Rewrote `tests/unit/test_bloghub_migration.py` to use `tmp_path` SQLite + compose fixtures via `AIPT_LAB_ROOT`, eliminating dependency on untracked local `bloghub-lab-master/source/data/bloghub.db`.
   - Updated `.github/workflows/ci.yml` to run Alembic migrations on both SQLite and `postgres:16-alpine`, execute `pytest -v`, run the synthetic smoke pipeline, and build the React/TypeScript frontend.
2. **Runtime Containment Separation**:
   - Updated `src/aipt/lab_lifecycle.py` to separate static compose checks (`compose_loopback_bound`, `compose_internal_network`) from `runtime_containment_verified` (`docker ps` inspection).
3. **Zero-Leakage & Fail-Closed Guarantees**:
   - `src/aipt/benchmark.py`: removed `or observations` fallback on empty held-out test partitions (raises `ValueError`).
   - `src/aipt/adapters.py`: `parse_zap_json` emits `"http_endpoint"` instead of `alert.get("name", "http_endpoint")`.
   - `src/aipt/rag.py`: added `"evaluator_private"` to `FORBIDDEN_CORPUS_PATTERNS`.
   - `src/aipt/experiment_runner.py`: added explicit `mode` (`"synthetic_smoke"` vs `"real_bloghub"`) rejecting synthetic observations and unverified containment in `"real_bloghub"` mode, and failing explicitly if `obs_res.accepted` is empty.
4. **LLM Error Taxonomy & OS Memory Instrumentation**:
   - `src/aipt/inference.py`: added `VulnReasonMetrics.error_taxonomy` classifying `timeout`, `service_unavailable`, `connection_failure`, `invalid_json`, `schema_validation_failure`, `unsupported_evidence`, and `successful_inference`.
   - `src/aipt/resource_monitor.py`: added `_get_process_rss_mb()` (`psapi.GetProcessMemoryInfo` on Windows, `resource.getrusage` on POSIX) populating `process_rss_mb` and `peak_process_rss_mb`.

## 2. Verified Checks
- `pytest -v`: **`56 passed, 1 warning in 134.81s`** (`0` failed, `0` skipped).
- `frontend` (`npm.cmd run build`): **`32 modules transformed`, `built in 963ms`** (exit `0`).
- Leakage regression suite (`tests/research/test_leakage_regression.py`): **`5/5 passed`**.

## 3. Honest Blockers & Human Actions Required (`BLOCKED` / `HUMAN_ACTION_REQUIRED`)
- **Docker (`BLOCKED`)**: `docker` CLI is not installed on this Windows host; live BlogHub container execution and runtime egress-isolation checks cannot run here.
- **Ollama (`BLOCKED`)**: `ollama` is not installed or listening on `127.0.0.1:11434`; live `VulnReason` (`qwen2.5:7b-instruct`) inference returns `blocked_ollama_unavailable` without fabrication.
- **PostgreSQL 16 Server (`BLOCKED` locally)**: `psql` is not installed on this Windows host; PostgreSQL 16 Alembic migrations are configured in `.github/workflows/ci.yml` for GitHub Actions.
- **Manual Baseline & Blinded Human Verification (`HUMAN_ACTION_REQUIRED`)**: Independent manual penetration test findings (`aipt manual-import`) and blinded reviewer verdicts (`POST /findings/{id}/reviews`) require human operator participation and were not fabricated.

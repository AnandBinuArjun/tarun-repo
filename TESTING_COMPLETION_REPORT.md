# AIPT-RF BlogHub Controlled Testing & Evaluation Completion Report

**Date**: 2026-12-04  
**Data Provenance Watermark**: `SYNTHETIC_SMOKE_ONLY` (software & pipeline verification on synthetic smoke fixtures; real BlogHub container trials, live Ollama inference, manual baseline, and human verification remain pending).

---

## 1. Completed Tasks
- **Timing & Resource Monitoring**: Implemented `src/aipt/timing.py` (`time.perf_counter_ns()`, UTC timestamps, phase separation, `compute_timing_stats`) and `src/aipt/resource_monitor.py` (`monitor_resources`).
- **Benchmark & Experiment Runner**: Implemented `src/aipt/benchmark.py` (5-seed sequential execution `[42, 101, 202, 303, 404]` with randomized model order per seed and honest failure preservation) and `src/aipt/experiment_runner.py` (`run_preflight`, `prepare_lab_manifests`, `execute_bloghub_workflow`).
- **Visualizations & Reports**: Implemented `src/aipt/visualizations.py` (PNG/SVG/PDF charts in `results/charts/`) and `src/aipt/report_generator.py` (Markdown, CSV, JSON, Excel `.xlsx`, and PDF reports in `results/`).
- **CLI & Scripts**: Added `aipt run-bloghub` in `src/aipt/cli.py`, `configs/bloghub.yaml`, `scripts/run_bloghub_experiment.py`, `scripts/run_all_models.py`, and `scripts/generate_final_report.py`.
- **Research Test Suite**: Added `tests/research/{test_timing,test_evaluation,test_reproducibility}.py`.

---

## 2. Actual Commands Executed & Outcomes
- `pytest -v` (with `BypassSandbox: true` for Windows `TestClient` loopback socketpairs):
  - **Result**: **`51 passed, 1 warning in 131.10s`** (exit `0`).
- `python scripts/run_bloghub_experiment.py` (with `PYTHONPATH=src;.`):
  - **Result**: **`Workflow completed: runs=15, charts=39, reports=16`** (exit `0`).

---

## 3. Model Execution Status & Measured Execution Times (`SYNTHETIC_SMOKE_ONLY`)
From `results/MODEL_COMPARISON_REPORT.md` (5 seeds: `42, 101, 202, 303, 404`):

| Model | Status | Mean Training (s) | Mean Inference (s) | Mean Peak Memory (MB) | Mean CPU (%) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **Manual Assessment** | `pending` | N/A | `pending` | N/A | N/A |
| **VulnForest** | `completed (5/5 runs)` | 85.8280 | 1.0231 | 3.6404 | 95.726 |
| **VulnNeural** | `completed (5/5 runs)` | 3.9761 | 0.0656 | 0.1496 | 69.828 |
| **VulnReason** | `blocked_ollama_unavailable` | 0.0000 | 1.4456 (fail time) | `blocked` | `blocked` |

---

## 4. Generated Artifacts
- **Preflight & Lab**: `results/preflight/{PREFLIGHT_REPORT.md,environment.json}`, `results/lab/{lab_manifest.json,snapshot_manifest.json,LAB_VALIDATION_REPORT.md}`
- **Experiments & Per-Model**: `results/experiments/{all_runs.csv,all_runs.json,experiment_manifest.json}`, `results/vulnforest/*`, `results/vulnneural/*`, `results/vulnreason/*`
- **Charts**: 39 files (`13` charts × `png`/`svg`/`pdf`) in `results/charts/`
- **Reports & Tables**: 16 files in `results/` including `FINAL_RESEARCH_REPORT.md`, `FINAL_RESEARCH_REPORT.pdf`, `MODEL_COMPARISON_REPORT.md`, `EXECUTION_TIME_REPORT.md`, `VULNERABILITY_COMPARISON_REPORT.md`, `RQ1_RESULTS.md`, `RQ2_RESULTS.md`, `RQ3_RESULTS.md`, `STATISTICAL_ANALYSIS_REPORT.md`, `HUMAN_VERIFICATION_REPORT.md`, `LIMITATIONS.md`, `REPRODUCIBILITY_REPORT.md`, `EXPERIMENT_FAILURES.md`, `summary.csv`, `summary.json`, `experiment_results.xlsx`.

---

## 5. Missing Dependencies, Failed Experiments & Pending Human Work
1. **Docker Unavailable**: `docker` CLI is not installed on this host; live BlogHub container execution (`127.0.0.1:5001`) is **blocked**.
2. **Ollama Unavailable**: `ollama` is not installed or reachable on `127.0.0.1:11434`; all 5 `VulnReason` runs failed honestly with `blocked_ollama_unavailable` (logged in `results/EXPERIMENT_FAILURES.md`).
3. **PostgreSQL Unavailable**: `psql` is not installed on this host; SQLite fallback used locally.
4. **Pending Human Work**: Real BlogHub evidence collection (`is_synthetic=false`), timed manual pentest baseline (`aipt manual-import`), and blinded human verification (`POST /findings/{id}/reviews`) remain pending. Academic completion cannot be claimed until these real trials are executed.

# Final Test Report

- **Date**: 2026-12-04
- **Branch**: `feat/aipt-rf-master-completion`
- **Python**: `3.12.10` (`Windows-11-10.0.26300-SP0`)
- **Command**: `pytest -v` (executed outside sandbox so `fastapi.testclient.TestClient` loopback socketpairs are permitted)

## Summary
- **Total Collected**: `70`
- **Passed**: `70`
- **Failed**: `0`
- **Skipped**: `0`
- **Warnings**: `1` (`StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated`)
- **Duration**: `259.34s (0:04:19)`

## Suites Covered
- `tests/integration/test_api_workflow.py` (`1 passed`)
- `tests/integration/test_manual_workflow.py` (`1 passed`)
- `tests/research/test_academic_deliverables.py` (`3 passed`)
- `tests/research/test_evaluation.py` (`1 passed`)
- `tests/research/test_leakage_regression.py` (`5 passed`)
- `tests/research/test_modes_and_demo.py` (`5 passed`)
- `tests/research/test_reporting_provenance.py` (`5 passed`)
- `tests/research/test_reproducibility.py` (`1 passed`)
- `tests/research/test_timing.py` (`2 passed`)
- `tests/security/test_security_and_reproducibility.py` (`5 passed`)
- `tests/unit/test_bloghub_migration.py` (`5 passed`)
- `tests/unit/test_evaluation_invariants.py` (`5 passed`)
- `tests/unit/test_forest.py` (`6 passed`)
- `tests/unit/test_ingest_split.py` (`6 passed`)
- `tests/unit/test_lab_adapters_and_safety.py` (`3 passed`)
- `tests/unit/test_neural.py` (`3 passed`)
- `tests/unit/test_rag.py` (`4 passed`)
- `tests/unit/test_schemas.py` (`9 passed`)

## Frontend Build Verification
- **Command**: `npm.cmd run build` (`tsc -b && vite build` in `frontend/`)
- **Result**: Exit `0` (`32 modules transformed`, `built in 963ms`).

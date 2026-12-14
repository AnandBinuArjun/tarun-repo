# Final Test Report

- **Date**: 2026-12-14
- **Branch**: `feat/aipt-rf-master-completion`
- **Python**: `3.12.10` (`Windows-11-10.0.26300-SP0`)
- **Command**: `pytest -v` (executed outside sandbox so `fastapi.testclient.TestClient` loopback socketpairs are permitted)

## 1. Full-Suite Baseline (Commit `070e772` — LLM-Only Architecture Migration)
- **Passed**: `75`
- **Failed**: `0`
- **Skipped**: `0`
- **Warnings**: `1` (`PytestDeprecationWarning: asyncio_default_fixture_loop_scope`)
- **Duration**: `179.93s (0:02:59)`

## 2. Targeted LLM-Only & Presentation Deliverables Verification (Commit `b5f9eb9`)
- **Command**: `pytest tests/unit/test_llm_only_architecture.py tests/research/test_llm_presentation_deliverables.py -v`
- **Collected**: `8`
- **Passed**: `8`
- **Failed**: `0`
- **Skipped**: `0`
- **Duration**: `17.29s`

### Tests Executed
- `tests/unit/test_llm_only_architecture.py::test_models_yaml_and_registry_are_llm_only` (`PASSED`)
- `tests/unit/test_llm_only_architecture.py::test_ollama_provider_rejects_external_urls` (`PASSED`)
- `tests/unit/test_llm_only_architecture.py::test_deterministic_verification_engine_outcomes` (`PASSED`)
- `tests/unit/test_llm_only_architecture.py::test_llm_runner_32_planned_runs_and_blocked_honesty` (`PASSED`)
- `tests/unit/test_llm_only_architecture.py::test_llm_adapter_validates_structured_json` (`PASSED`)
- `tests/research/test_llm_presentation_deliverables.py::test_llm_presentation_numerical_consistency` (`PASSED`)
- `tests/research/test_llm_presentation_deliverables.py::test_20_diagrams_and_35_charts_exist` (`PASSED`)
- `tests/research/test_llm_presentation_deliverables.py::test_deliverables_pptx_docx_xlsx_and_viva` (`PASSED`)

*Note: `test_llm_presentation_deliverables.py` adds 3 tests on top of the 75-test full-suite baseline (`75 + 3 = 78` total tests in repository). Legacy ML tests (`test_forest.py`, `test_neural.py`) were archived to `archive/legacy_ml_20261214/` during the LLM-only migration.*

## 3. Frontend Build Verification
- **Command**: `npm.cmd run build` (`tsc -b && vite build` in `frontend/`)
- **Result**: Exit `0` (`32 modules transformed`, `built in 2.07s`).

## 4. Related Documentation
- [FINAL_COMPLETION_REPORT.md](FINAL_COMPLETION_REPORT.md)
- [LLM_ONLY_OVERVIEW.md](models/LLM_ONLY_OVERVIEW.md)

# AIPT-RF Test Matrix

| Suite | Purpose | Status |
| :--- | :--- | :--- |
| `tests/unit/test_llm_only_architecture.py` | LLM-only registry, Ollama loopback guard, deterministic verification (`SUPPORTED`/`INCONCLUSIVE`/`REJECTED`), 32-run orchestrator, JSON schema validation | `PASSED` (`5/5`) |
| `tests/research/test_llm_presentation_deliverables.py` | Presentation numerical consistency, 20 diagrams + 35 charts, DOCX/PDF/XLSX/PPTX/Viva deliverables | `PASSED` (`3/3`) |
| `tests/unit/test_bloghub_migration.py` | Portable `tmp_path` BlogHub fixtures, containment checks, snapshot hash API | `PASSED` (in `75`-test baseline) |
| `tests/integration/test_api_workflow.py` | End-to-end API workflow | `PASSED` (in `75`-test baseline) |
| `tests/integration/test_manual_workflow.py` | Timed manual baseline API workflow | `PASSED` (in `75`-test baseline) |
| `tests/security/test_security_and_reproducibility.py` | Prompt injection wrapping, external URL blocking, path traversal, RBAC/SQLi | `PASSED` (in `75`-test baseline) |
| `tests/research/test_leakage_regression.py` | Dataset leakage & split integrity regression | `PASSED` (in `75`-test baseline) |
| Frontend Build (`frontend/`) | `npm.cmd run build` (`tsc -b && vite build`) | `PASSED` (`32 modules transformed`, `2.07s`) |

*Legacy `test_forest.py` and `test_neural.py` were archived under `archive/legacy_ml_20261214/` in commit `070e772`.*

See [FINAL_TEST_REPORT.md](FINAL_TEST_REPORT.md) for full execution details.

# Repository Gap Audit (Phase 0)

**Date**: 2026-11-29  
**Audit Method**: Direct inspection of workspace files and executed baseline checks.  
**Important**: Synthetic smoke-test outputs in `results/synthetic_smoke/` are debugging checks only, never scientific results.

---

## 1. Environment & Toolchain Status
- **OS**: Windows (PowerShell 5.1; `.ps1` script execution disabled by local ExecutionPolicy).
- **Python**: `3.12.10` (`pytest`, `fastapi`, `sqlalchemy`, `alembic`, `scikit-learn`, `torch`, `pandas`, `scipy`, `joblib` installed).
- **Node / npm**: `node v26.13.0`, `npm.cmd 11.20.0` (`frontend/node_modules` installed, `frontend/dist` builds).
- **Git**: **Not installed** on this host (`git` not on PATH; `.git/` not initialized). Branch/PR creation is **blocked** on host Git installation.
- **PostgreSQL / Docker**: Checked in Phase 0; SQLite (`aipt_rf.db`) currently active in `.env`.
- **Ollama**: **Not installed** on this host; `VulnReason` live LLM inference is **blocked** on local Ollama + `qwen2.5:7b-instruct`.
- **FAISS native DLL**: `faiss-cpu` `_swigfaiss` DLL fails to initialize on this Windows host; `src/aipt/rag.py` uses `numpy_flat_ip_fallback`.

---

## 2. Documentation vs. Code Discrepancies

| Area | Documentation Claim | Actual Code / State | Status |
| :--- | :--- | :--- | :--- |
| **Canonical Matching (P0)** | `EVALUATION.md`, `GROUND_TRUTH.md`: Match findings to canonical truth `target + snapshot + component + location + CWE`; unknowns/unmatched reported separately. | Predictors (`train_forest.py`, `train_neural.py`, `features.py`) set `component=obs.source` and `location=obs.snapshot_id`, causing `0%` match against `synthetic_ground_truth.json` (`TP=0`). `evaluate.py` counts unmatched predictions as `FP` automatically. | **Broken (P0)** |
| **Coverage Metric (P0)** | `EVALUATION.md`: Detection coverage in `[0, 1]`. | `evaluate.py` computes `(tp + fp + unknown_matched) / (present + absent)`, yielding `1.1` (forest) and `3.0` (neural). | **Broken (P0)** |
| **Authentication (P0)** | `SECURITY.md`: No hardcoded credentials; distinct roles; fail closed. | `backend/auth.py` and `frontend/src/App.tsx` contain fallback/pre-filled `local-*-token-change-me` tokens. | **Gap (P0)** |
| **Database (P0/P1)** | `DATABASE_SCHEMA.md`, `DEPLOYMENT.md`: PostgreSQL with Alembic. | `backend/db.py` defaults to SQLite; Alembic migration `0001` generated against SQLite. | **Partial (P1)** |
| **Run Orchestration (P0/P1)** | `API_CONTRACTS.md`: `POST /runs` executes registered models. | `backend/routes/runs.py` only executes `rule_baseline`; `vuln_forest`, `vuln_neural`, `vuln_reason` stay `pending`. | **Gap (P0)** |
| **Frontend Pages (P1)** | `DESIGN.md`: 13+ functional pages (Lab Inventory, Model Registry, Manual Baseline, Experiment Builder, Human Review, RQ1/2/3, Stats, Export, Audit). | `frontend/src/App.tsx` has placeholder empty-state text for `lab`, `models`, `manual`, `experiments` and lacks interactive review submission, run launch/cancel, and plots. | **Partial (P1)** |
| **CI/CD (P1)** | `TESTING.md`: Automated lint, typecheck, security, migration, and smoke tests. | No `.github/workflows/` directory exists yet. | **Missing (P1)** |
| **README Commands** | `README.md` lists `aipt import` etc. as "Proposed commands (to be implemented)". | `src/aipt/cli.py` implements `import`, `split`, `manual-import`, `build-index`, `train`, `predict`, `evaluate`, but `pip install -e .` hits user site-packages permissions without `.venv`. | **Stale Docs** |
| **Real Lab & Human Study** | `RESEARCH_METHODOLOGY.md`, `LAB_SETUP.md`, `MANUAL_PENTEST.md`: Isolated VMs, manual baseline, blinded human review. | No real lab VMs, real observations, manual pentest trials, or human adjudication records exist. | **Blocked (Operator)** |

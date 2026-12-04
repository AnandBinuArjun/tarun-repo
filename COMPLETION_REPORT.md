# AIPT-RF BlogHub-Only Completion Report

**Date**: 2026-12-04  
**Baseline Commit**: `ccc0e0d`  
**Sole Authorised Target**: BlogHub (`bloghub-lab-master/`, `127.0.0.1:5001`)  
**Scientific Honesty**: No real BlogHub VM trials, live Ollama `qwen2.5:7b-instruct` evaluations, or human assessor/reviewer studies were executed on this host. All numerical outputs in `results/synthetic_smoke/` and `artifacts/p1_export/` are synthetic smoke checks only.

---

## 1. Verified Test Commands & Actual Outcomes
- **`pytest -v`** (executed with `BypassSandbox: true` for Windows `TestClient` loopback socketpairs):
  - **Result**: **47 passed, 1 warning in 37.26s** (exit `0`).
  - Includes all 42 baseline unit/integration/security tests plus 5 new BlogHub migration tests in `tests/unit/test_bloghub_migration.py`.
- **`cd frontend && npm.cmd run build`**:
  - **Result**: `tsc -b && vite build` succeeded (`✓ 32 modules transformed`, `✓ built in 1.41s`, exit `0`).

---

## 2. Implemented BlogHub-Only Migration Items
- **Phase 0 (Audit & Specs)**: `docs/BLOGHUB_MIGRATION_AUDIT.md`, updated `ARCHITECTURE.md`, `PRD.md`, `LAB_SETUP.md`, `SECURITY.md`, `RESEARCH_METHODOLOGY.md`, `API_CONTRACTS.md`, `README.md`, `configs/experiment.yaml`.
- **Phase 1 (Containment & Lifecycle)**: Hardened `bloghub-lab-master/source/docker-compose.yml` (`127.0.0.1:5001:5000`, `no-new-privileges:true`, `internal: true` network), fixed `bloghub-lab-master/start.sh` & `bloghub-lab-master/README.md`, locked `LabScopePolicy` to BlogHub (`src/aipt/safety.py`), added `validate_loopback_url` (`urlparse` exact host), and implemented `src/aipt/lab_lifecycle.py`.
- **Phases 2–3 (Evidence Contract & Models)**: Added `lab_id`, `trial_id`, `role_context` to `Observation` (`src/aipt/schemas.py`), mixed synthetic/real rejection & `bloghub_only` scope enforcement (`src/aipt/ingest.py`), `follow_redirects=False` & `trust_env=False` in Ollama clients, BlogHub source/verifier/report exclusion in `src/aipt/rag.py`, and `chunks.json` SHA-256 + `embed_model` verification.
- **Phases 4–6 (Backend, UI & Tests)**: Added `backend/routes/lab.py` (`GET /lab/status`, `POST /lab/snapshots/verify`), mixed-batch rejection in `POST /observations/import`, `Lab Control` & `Evidence` UI in `frontend/src/App.tsx`, and `tests/unit/test_bloghub_migration.py`.

---

## 3. Unresolved Blockers Requiring Operator / Host Action
1. **Docker / BlogHub Live Container**: Running `bloghub-lab-master/source/docker-compose.yml` inside an isolated disposable VM.
2. **PostgreSQL 16**: Verifying Alembic migrations against live PostgreSQL 16 (`docker compose up -d postgres && alembic upgrade head`).
3. **Live Ollama (`VulnReason`)**: Installing Ollama locally, pulling `qwen2.5:7b-instruct`, and running `ollama serve` on `127.0.0.1:11434`.
4. **Real Study Execution**: Collecting real BlogHub observations (`is_synthetic=false`), conducting timed manual pentest trials, and completing blinded human adjudications per `docs/EXPERIMENT_CHECKLIST.md`.

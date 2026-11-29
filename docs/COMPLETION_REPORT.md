# AIPT-RF Completion Report

**Date**: 2026-11-29  
**Scope**: Engineering completion, canonical matching/evaluation repair, security hardening, unified model orchestration, CI, and documentation.  
**Scientific Honesty**: No real laboratory VMs, manual pentest trials, or live Ollama `qwen2.5:7b-instruct` evaluations were executed on this host. All numerical outputs in `artifacts/p1_export/` and `results/synthetic_smoke/` are synthetic software smoke checks only.

---

## 1. Verified Test Commands & Results
- **`pytest -v`** (executed with `BypassSandbox: true` for `TestClient` loopback socketpairs on Windows):
  - **Result**: **42 passed, 1 warning in 42.07s** (exit 0).
  - Suites: `tests/unit/` (36 tests), `tests/integration/test_api_workflow.py` (1 end-to-end test covering `rule_baseline`, `vuln_forest`, `vuln_neural`, model registry, idempotency, cancellation, blinded review, and CSV/JSON export), `tests/security/test_security_and_reproducibility.py` (5 tests covering fail-closed auth `503`/`403`, weak token rejection, SQLi, prompt injection wrapping, external URL blocking, and cluster bootstrap).
- **`cd frontend && npm.cmd run build`**:
  - **Result**: `tsc -b && vite build` succeeded (`✓ 32 modules transformed`, `✓ built in 830ms`, exit 0).
- **Phase 1 Diagnostic & Repaired Smoke Pipeline**:
  - `python -m aipt.cli diagnose --findings results/synthetic_smoke/predictions/findings_4086ac51-9e6b-48fd-9da1-906e29450b14.json --ground-truth data/fixtures/synthetic_ground_truth.json` → confirmed historical `TP=0` was caused by `component` (`11/11`) and `location` (`11/11`) mismatches (`docs/PHASE1_RCA.md`).
  - Re-running `import -> split -> train --model forest -> predict -> export_results.py` produced `artifacts/p1_export/evaluation_summary.json` with `vuln_forest` (`tp=2, fp=2, fn=4, pending_review=7, coverage=0.333333`) and `rule_baseline` (`tp=6, fp=0, fn=0, coverage=1.0`).

---

## 2. Completed Items
- **Phase 0**: `docs/REPOSITORY_GAP_AUDIT.md`, `docs/IMPLEMENTATION_PLAN.md`.
- **Phase 1**: `src/aipt/diagnose.py`, `CanonicalIdentityV2` & `AdjudicationState` (`src/aipt/schemas.py`), 1-to-1 matching & `pending_review` separation & `[0,1]` `coverage` (`src/aipt/evaluate.py`), `docs/PHASE1_RCA.md`, `tests/unit/test_evaluation_invariants.py`.
- **Phase 2**: Fail-closed SHA-256 constant-time RBAC (`backend/auth.py`), `scripts/generate_tokens.py`, `.env.example`, `/health/dependencies` (`backend/main.py`), `.github/workflows/ci.yml`.
- **Phase 3**: Unified `backend/runner.py` (`rule_baseline`, `vuln_forest`, `vuln_neural`, `vuln_reason`), job lifecycle (`queued -> running -> completed|failed|cancelled|abstained`), idempotency & cancellation (`backend/routes/runs.py`), model registry (`backend/routes/models.py`).
- **Phases 4–5**: `src/aipt/safety.py` (`LabScopePolicy`, kill switch), `src/aipt/adapters.py` (offline Nmap XML & ZAP JSON parsers), `cohens_kappa` (`src/aipt/statistics.py`), `docs/LAB_PROTOCOL.md`, `docs/DATASET_CARD.md`, `docs/ASSESSOR_PROTOCOL.md`.
- **Phases 6–7**: Watermarked & SHA-256-manifested exports (`scripts/export_results.py`), expanded interactive dashboard & typed API client (`frontend/src/App.tsx`, `frontend/src/api/client.ts`).
- **Phase 8**: `tests/unit/test_lab_adapters_and_safety.py`, `README.md`, `docs/TEST_MATRIX.md`, `docs/EXPERIMENT_CHECKLIST.md`, `docs/DISSERTATION_RESULT_TEMPLATE.md`.

---

## 3. Unresolved Blockers Requiring Operator / Host Action
1. **Git / GitHub PR**: `git` is not installed on this Windows host; branch creation and PR to `https://github.com/AnandBinuArjun/tarun-repo` are blocked until Git for Windows is installed.
2. **PostgreSQL 16 Live Verification**: Neither `docker` nor a local `postgresql` server is installed on this host; Alembic migrations were verified on SQLite, while PostgreSQL 16 verification remains blocked until `docker compose up -d postgres` is run.
3. **Live Ollama `VulnReason` Inference**: `ollama` is not installed on this host; live `qwen2.5:7b-instruct` runs are blocked until `ollama serve` is running locally.
4. **FAISS Native DLL**: `faiss-cpu` `_swigfaiss` DLL fails to initialize on this Windows host; `src/aipt/rag.py` uses `numpy_flat_ip_fallback` (identical cosine similarity).
5. **Real Laboratory Data & Human Trials**: Isolated VM setup (DVWA/Juice Shop/WebGoat), manual pentest baseline submissions, and blinded human adjudications require human operator execution per `docs/EXPERIMENT_CHECKLIST.md`.

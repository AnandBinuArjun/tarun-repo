# Implementation progress

## Phase 1 — Scaffold, schemas, docs, fixtures and tests
- **Date**: 2026-11-28
- **Status**: Completed (smoke-tested on synthetic schemas/fixtures)
- **Completed tasks**:
  - Created repository structure: `configs/{experiment.yaml,models.yaml}`, `data/{raw,processed,splits,knowledge,fixtures}/`, `src/aipt/`, `scripts/`, `tests/{unit,integration,security}/`, `artifacts/`, `pyproject.toml`, `.env.example`, `.gitignore`, `docker-compose.yml`.
  - Implemented versioned Pydantic v2 data contracts in `src/aipt/schemas.py` (`Observation`, `LabelRecord`, `Finding`, `RawPrediction`, `GroundTruthRecord`, `ReviewRecord`, `ManualBaselineSubmission`, `SplitManifest`, `RAGResponseSchema`, `RunRecord`, `MetricRecord`, `build_canonical_key`, `deduplicate_findings`).
  - Created synthetic smoke-test fixture generator `scripts/generate_synthetic_fixtures.py` and generated `data/fixtures/synthetic_observations.json`, `synthetic_labels.json`, `synthetic_ground_truth.json`, and `synthetic_knowledge/cwe_reference.json`.
  - Created `src/aipt/cli.py` base CLI.
- **Commands & actual test outputs**:
  - `python scripts/generate_synthetic_fixtures.py` -> `Generated synthetic fixtures in data/fixtures` (exit 0)
  - `pytest tests/unit/test_schemas.py -v` -> `9 passed in 0.32s` (exit 0)
- **Unresolved issues / notes**:
  - `pip install -e . --no-build-isolation --no-deps` failed because `setuptools` is not installed in the offline Python environment; `pytest` uses `pythonpath = ["src", "."]` from `pyproject.toml`.
  - ML dependencies (`scikit-learn`, `torch`, `faiss-cpu`, `numpy`, `pandas`, `scipy`, `joblib`) are not yet installed in the environment.
- **Next actions**:
  - Phase 2: Implement `src/aipt/ingest.py`, `src/aipt/split.py`, manual baseline ingestion, CLI subcommands, and unit tests.

## Phase 2 — Evidence import, labels, grouped split and manual baseline
- **Date**: 2026-11-28
- **Status**: Completed (smoke-tested on synthetic fixtures)
- **Completed tasks**:
  - Implemented `src/aipt/ingest.py` (`import_observations`, `import_labels`, `import_ground_truth`, `ingest_manual_baseline`) with bounded upload sizes, path traversal checks, SHA-256 verification, unsanitised secret rejection, content-hash deduplication, and token-Jaccard near-duplicate detection.
  - Implemented `src/aipt/split.py` (`create_grouped_split`) with disjoint group-level train/validation/test splitting, deterministic seed shuffling, cross-split normalized text leakage checks, and frozen `SplitManifest` hashing.
  - Wired `import`, `split`, and `manual-import` commands in `src/aipt/cli.py`.
  - Added unit tests in `tests/unit/test_ingest_split.py`.
- **Commands & actual test outputs**:
  - `pytest tests/unit -v` -> `15 passed in 0.46s` (exit 0)
  - `python -m aipt.cli import --observations data/fixtures/synthetic_observations.json --labels data/fixtures/synthetic_labels.json --out data/processed` -> `Imported 11 observations (rejected=0, duplicates=0, batch_sha256=2f8b2a7e1e6f...)`, `Imported 11 labels (rejected=0)` (exit 0)
  - `python -m aipt.cli split --observations data/processed/observations.json --seed 42 --out data/splits/split_manifest.json` -> `Split manifest saved to data\splits\split_manifest.json (hash=69340913c084..., train=4, val=1, test=1)` (exit 0)
- **Next actions**:
  - Phase 3: Install ML dependencies (or verify offline availability), implement `src/aipt/features.py`, `src/aipt/train_forest.py`, `src/aipt/evaluate.py` (core metrics), deterministic rule baseline, and VulnForest unit tests.

## Phases 3–8 — Models, RAG, Database/API, UI, Statistics, and Security
- **Date**: 2026-11-28
- **Status**: Completed (smoke-tested on synthetic fixtures; no real laboratory experimental results collected yet)
- **Completed tasks**:
  - **Phase 3 (VulnForest)**: Implemented `src/aipt/features.py` (`ColumnTransformer`, `build_label_matrix`, `DeterministicRuleBaseline`), `src/aipt/train_forest.py` (`train_vuln_forest`, `predict_vuln_forest`, SHA-256 artifact verification, validation-only threshold selection, abstention for single-class/insufficient labels), and `src/aipt/evaluate.py` (precision/recall/F1/FDR/coverage/abstention with null on zero denominators, unknown separation, RQ2/RQ3 metrics).
  - **Phase 4 (VulnNeural)**: Implemented `src/aipt/train_neural.py` (`VulnMLP`, `masked_bce_with_logits_loss`, `AdamW`, early stopping on validation loss, CPU/GPU selection, SHA-256 verified `state_dict` + preprocessor persistence).
  - **Phase 5 (VulnReason)**: Implemented `src/aipt/rag.py` (corpus isolation against ground-truth/labels/manual-reports, local embedders, FAISS `IndexFlatIP` with exact NumPy IP fallback if host `_swigfaiss` DLL fails to load) and `src/aipt/inference.py` (`OllamaLocalTransport` loopback-only, `<UNTRUSTED_EVIDENCE>`/`<UNTRUSTED_REFERENCE>` delimiters, strict `RAGResponseSchema` and citation/doc-ID validation, null confidence).
  - **Phase 6 (Database & API)**: Implemented `backend/db.py`, `backend/models.py` (14 tables), `backend/auth.py` (analyst/reviewer/evaluator RBAC), `backend/routes/{observations,experiments,runs,reviews,ground_truth}.py`, `backend/main.py`, `alembic.ini`, `migrations/env.py`, and initial Alembic migration `migrations/versions/*_initial.py`.
  - **Phase 7 (Dashboard & Statistics)**: Implemented `src/aipt/statistics.py` (target-cluster bootstrap CIs, paired comparisons with `min_independent_groups=6` guard, Holm-Bonferroni correction) and `frontend/` React + TypeScript dark research dashboard (`frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/index.css`).
  - **Phase 8 (Security & Reproducibility)**: Implemented `tests/security/test_security_and_reproducibility.py` and verified all unit, integration, and security tests.
- **Commands & actual test outputs**:
  - `alembic revision --autogenerate -m "initial"; alembic upgrade head` -> exit 0 (initial migration generated and applied to local SQLite schema).
  - `pytest tests/unit -v` -> `25 passed in 14.76s` (exit 0).
  - `pytest tests/integration tests/security -v` (run outside sandbox for `TestClient` loopback socketpair) -> `6 passed, 1 warning in 4.15s` (exit 0).
  - `python -m aipt.cli train --model forest ...` -> `Trained VulnForest-1.0.0: features=170, sha=7aea0cbeff84...` (exit 0).
  - `python -m aipt.cli train --model neural ...` -> `Trained VulnNeural-1.0.0: epochs=11, best_val_loss=0.694103, sha=e6be15259348...` (exit 0).
  - `python -m aipt.cli build-index ...` -> `Built FAISS index: docs=4, chunks=4, sha=55282734da83...` (exit 0).
  - `python -m aipt.cli predict --model forest/neural/rules ...` -> `deduplicated_findings=11 / 30 / 6` (exit 0).
- **Unresolved issues / environment notes**:
  - `faiss-cpu` native `_swigfaiss` DLL failed to initialize on this Windows host; `src/aipt/rag.py` falls back cleanly to exact NumPy inner-product search (`numpy_flat_ip_fallback`) with identical cosine-similarity semantics and SHA-256 verification.
  - `ollama` CLI/daemon is not installed on this host, so `VulnReason` was smoke-tested with a deterministic `StubLocalTransport`; live `qwen2.5:7b-instruct` inference requires running `ollama serve` locally.
  - `frontend` `npm.cmd install` / `npm.cmd run build` was not executed.
  - `pip install -e . --no-build-isolation --no-deps` hit `[WinError 5] Access is denied` on user site-packages (`C:\Users\Arun G\AppData\Roaming\Python`); run CLI via `PYTHONPATH=src python -m aipt.cli ...` or inside a `.venv`.
  - **No real laboratory data or human trials have been executed yet**; all test results above are from synthetic smoke-test fixtures only.

## Saved Synthetic Run Results
- **Date**: 2026-11-28
- **Saved Location**: `results/synthetic_smoke/` (tracked JSON/CSV outputs and manifests; large binary `.joblib`/`.pt` checkpoints remain in gitignored `artifacts/`).
  - `results/synthetic_smoke/evaluation_summary.json` & `evaluation_summary.csv`
  - `results/synthetic_smoke/predictions/{run,raw,findings}_*.json` for `vuln_forest` (`4086ac51-9e6b-48fd-9da1-906e29450b14`), `vuln_neural` (`fb5cb5be-d051-4e0e-88cc-9f8d96ab163e`), `vuln_reason` (`b2c759ec-cbcb-44e2-a7d0-ed29d92ce4ab`), and `rule_baseline` (`b1f5fcd9-ae5d-464c-a056-aff18000ea63`).
  - `results/synthetic_smoke/manifests/` (`vuln_forest_manifest.json`, `vuln_forest_permutation_importance.json`, `vuln_neural_manifest.json`, `vuln_reason_corpus_manifest.json`).
- **Note**: `vuln_reason` abstained (`0` candidates) because `ollama` is not running on `127.0.0.1:11434` (`parsed_ok: false` recorded in `raw_b2c759ec-cbcb-44e2-a7d0-ed29d92ce4ab.json`).

## Phases 0–8 Completion Audit & Repairs (2026-11-29)
- **Date**: 2026-11-29
- **Completed**:
  - Phase 0: `docs/REPOSITORY_GAP_AUDIT.md`, `docs/IMPLEMENTATION_PLAN.md`.
  - Phase 1: `src/aipt/diagnose.py`, `CanonicalIdentityV2` & `AdjudicationState` (`src/aipt/schemas.py`), repaired `evaluate.py` (`pending_review` != FP, `coverage in [0,1]`), `docs/PHASE1_RCA.md`, `tests/unit/test_evaluation_invariants.py`.
  - Phase 2: Fail-closed `backend/auth.py`, `scripts/generate_tokens.py`, `/health/dependencies`, `.github/workflows/ci.yml`.
  - Phase 3: `backend/runner.py`, `backend/routes/models.py`, `backend/routes/runs.py` (lifecycle, idempotency, cancel).
  - Phases 4–5: `src/aipt/safety.py`, `src/aipt/adapters.py`, `cohens_kappa` (`src/aipt/statistics.py`), `docs/{LAB_PROTOCOL,DATASET_CARD,ASSESSOR_PROTOCOL}.md`.
  - Phases 6–8: `scripts/export_results.py`, interactive `frontend/src/App.tsx`, `README.md`, `docs/{COMPLETION_REPORT,TEST_MATRIX,EXPERIMENT_CHECKLIST,DISSERTATION_RESULT_TEMPLATE}.md`.
- **Verified Test Outputs**:
  - `pytest -v` -> **`42 passed, 1 warning in 42.07s`** (exit 0).
  - `cd frontend; npm.cmd run build` -> **`✓ built in 830ms`** (exit 0).
- **Blockers**: `git`, `docker`/PostgreSQL 16, `ollama`, and real lab/human trials remain pending operator environment setup (see `docs/COMPLETION_REPORT.md`).

## BlogHub-Only Architecture Migration (2026-12-04)
- **Date**: 2026-12-04
- **Baseline Commit**: `ccc0e0d`
- **Completed**:
  - **Phase 0**: Audited `bloghub-lab-master/` (`source/app.py`, `source/docker-compose.yml`, `reports/`, `v01-v10`, `verifier.py`), documented port discrepancy (`5001:5000` vs `8000` in README/start.sh) in `docs/BLOGHUB_MIGRATION_AUDIT.md`, and updated core spec docs (`ARCHITECTURE.md`, `LAB_SETUP.md`, `SECURITY.md`, `PRD.md`, `RESEARCH_METHODOLOGY.md`).
  - **Phase 1**: Hardened `bloghub-lab-master/source/docker-compose.yml` (`127.0.0.1:5001:5000`, `no-new-privileges:true`, `internal: true` network for `mailhog`/`phpmailer`/`internal_service`), fixed `bloghub-lab-master/start.sh`, locked `LabScopePolicy` to BlogHub, added `validate_loopback_url` (`urlparse` exact host), and implemented `src/aipt/lab_lifecycle.py`.
  - **Phase 2–3**: Added `lab_id`, `trial_id`, `role_context` to `Observation`, rejected mixed synthetic/real batches in `ingest.py`, enforced `follow_redirects=False` & `trust_env=False` in Ollama clients, blocked `bloghub-lab-master` evaluator scripts/reports in `rag.py`, and verified `chunks.json` SHA-256 & `embed_model` compatibility.
  - **Phase 4–6**: Added `backend/routes/lab.py` (`/lab/status`, `/lab/snapshots/verify`), mixed-dataset rejection in `POST /observations/import`, `Lab Control` & `Evidence` UI updates in `frontend/src/App.tsx`, and `tests/unit/test_bloghub_migration.py`.

## Controlled Testing, Benchmarking & Reporting Suite (2026-12-04)
- **Date**: 2026-12-04
- **Implemented**: `configs/bloghub.yaml`, `src/aipt/{timing,resource_monitor,benchmark,experiment_runner,visualizations,report_generator}.py`, `scripts/{run_bloghub_experiment,run_all_models,generate_final_report}.py`, `tests/research/{test_timing,test_evaluation,test_reproducibility}.py`, `TESTING_COMPLETION_REPORT.md`.
- **Actual Command Results**:
  - `pytest -v` -> **`51 passed, 1 warning in 131.10s`** (exit `0`).
  - `python scripts/run_bloghub_experiment.py` -> **`Workflow completed: runs=15, charts=39, reports=16`** (exit `0`, `SYNTHETIC_SMOKE_ONLY`).
- **Blockers Recorded**: `docker` unavailable, `ollama` unavailable (`blocked_ollama_unavailable` on 5/5 `VulnReason` runs), `psql` unavailable, manual baseline & human verification pending.


## Master Completion — Portable CI, Zero-Leakage Audit, Error Taxonomy & OS RSS
- **Date**: 2026-12-04
- **Branch**: `feat/aipt-rf-master-completion`
- **Status**: Software & automated test suite `VERIFIED`; live Docker/Ollama/PostgreSQL/human trials `BLOCKED` / `HUMAN_ACTION_REQUIRED`
- **Completed tasks**:
  - Updated `src/aipt/lab_lifecycle.py` with `AIPT_LAB_ROOT` override and separate static compose checks vs `runtime_containment_verified`.
  - Rewrote `tests/unit/test_bloghub_migration.py` with portable `tmp_path` fixtures and updated `.github/workflows/ci.yml` with `postgres:16-alpine` Alembic validation.
  - Eliminated leakage vectors in `src/aipt/benchmark.py` (no fallback on empty test partition), `src/aipt/adapters.py` (`"http_endpoint"` instead of scanner alert name), `src/aipt/rag.py` (`"evaluator_private"` forbidden pattern), and `src/aipt/experiment_runner.py` (`mode="real_bloghub"` strict enforcement).
  - Added `VulnReasonMetrics.error_taxonomy` in `src/aipt/inference.py`, OS process RSS tracking (`_get_process_rss_mb`) in `src/aipt/resource_monitor.py`, and 5 regression tests in `tests/research/test_leakage_regression.py`.
  - Generated `docs/{FINAL_GAP_AUDIT,RESEARCH_REQUIREMENTS_MATRIX,COMPLETION_TRACKER,KNOWN_BLOCKERS,CI_VALIDATION_REPORT,DATA_LEAKAGE_AUDIT,FINAL_TEST_REPORT,FINAL_COMPLETION_REPORT}.md` and `results/testing/{test_summary,test_failures}.json`.
- **Commands & actual test outputs**:
  - `pytest -v` (outside sandbox for `TestClient` loopback socketpairs) -> `56 passed, 1 warning in 134.81s` (exit `0`).
  - `npm.cmd run build` (`frontend/`) -> `32 modules transformed`, `built in 963ms` (exit `0`).

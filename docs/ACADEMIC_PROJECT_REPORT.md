# AIPT-RF: An Offline, Reproducible Research Framework for Comparing Manual Security Assessment with Machine Learning and Retrieval-Augmented Local LLM Evidence Analysis

**Document Type**: MSc-Level Academic Technical & Methodology Report  
**Date**: 2026-11-29  
**Project**: AI-Assisted Penetration Testing Research Framework (AIPT-RF)  
**Target Repository**: `https://github.com/AnandBinuArjun/tarun-repo`

---

## Abstract

This report documents the architecture, implementation, methodological safeguards, and software verification of **AIPT-RF**, a local, offline-first research framework designed to evaluate AI-assisted security evidence analysis against manual penetration testing in a controlled virtual laboratory. The framework implements three independent AI models—**VulnForest** (One-vs-Rest Random Forest), **VulnNeural** (PyTorch Multi-Layer Perceptron with masked binary cross-entropy), and **VulnReason** (local Retrieval-Augmented Generation over defensive CWE/NVD/OWASP references via Ollama)—alongside a deterministic rule-based control (**DeterministicRuleBaseline**) and a locked manual assessment workflow. All models operate exclusively on sanitised, SHA-256-verified security observations without autonomous scanning, exploitation, or external network access. Software verification across 42 automated tests (unit, integration, and security) and a production frontend build passed; however, **real laboratory VM trials, live Ollama inference, and human assessor evaluations remain pending operator execution**, and all numerical outputs currently in the repository represent synthetic smoke-test checks only.

---

## 1. Introduction and Research Questions

Evaluating AI models for vulnerability identification requires strict separation between software engineering verification and empirical security findings. Prior tool-oriented comparisons often suffer from data leakage (exposing ground-truth labels or scanner verdicts to models), random row-level splits across near-duplicate observations, uncalibrated or fabricated confidence scores, and conflating unadjudicated predictions with confirmed false positives.

AIPT-RF is engineered to answer three preregistered research questions under matched-input experimental conditions:

1. **RQ1 (Performance & Reliability)**: How do precision, recall, F1, false discovery rate, false negatives, detection coverage, wall time, resource usage, and repeated-trial stability of AI-assisted evidence analysis compare with manual assessment under a fixed evidence and time budget?
2. **RQ2 (Verified Additional Findings)**: To what extent do AI models identify genuinely additional, independently verified vulnerabilities beyond the manual baseline, while separating candidate novelty from adjudicated novelty and pending/unknown predictions?
3. **RQ3 (Limitations & Human Verification Effort)**: What are the failure modes (invalid JSON/schema, unsupported evidence citations, hallucinated identifiers, retrieval failures, abstentions) and human verification costs (active review seconds, reviewer corrections, pre-/post-adjudication shifts) of each approach?

---

## 2. System Architecture and Shared Data Contracts

### 2.1 End-to-End Pipeline
The system follows a strict unidirectional, auditable pipeline implemented in `src/aipt/` and `backend/`:

```text
Offline Lab Exports / Synthetic Fixtures
  -> Ingestion Validator (bounded size, SHA-256, secret rejection, near-dup check)
  -> Grouped Split Manifest (disjoint by family_id, cross-split text leakage check)
  -> Shared Feature Pipeline (fit on train split only)
  -> Independent Model Adapters (VulnForest / VulnNeural / VulnReason / RuleBaseline)
  -> Immutable Raw Predictions + Canonical Findings (Identity v2)
  -> Blinded Human Review & Adjudication (PostgreSQL/SQLite + Alembic + RBAC)
  -> Evaluation Engine & Target-Cluster Statistical Export (JSON / CSV + SHA-256)
```

### 2.2 Versioned Data Contracts (`src/aipt/schemas.py`)
- **`Observation`**: Captures `observation_id`, `target_alias`, `snapshot_id`, `family_id`, `evidence_type`, `sanitised_text`, `structured_features`, `source`, UTC `collection_time`, `sha256`, and `is_synthetic`. Content integrity is verified deterministically via `verify_sha256()`.
- **`LabelRecord`**: Enforces an explicit tri-state `LabelState` (`present`, `absent`, `unknown`). Crucially, `unknown` is never coerced to negative (`absent`).
- **`CanonicalIdentityV2` & `Finding`**: Defines canonical vulnerability identity as `target_alias | snapshot_id | component | location | CWE` (`identity_version="2.0.0"`), with POSIX path normalization (`normalize_location`), CWE regex validation (`normalize_cwe`), and `location_aliases`. Non-abstained findings must cite at least one `observation_id`.
- **`AdjudicationState`**: Separates `confirmed_present`, `confirmed_absent`, `pending_review`, `disputed`, and `unassessable`.
- **`RawPrediction` & `ReviewRecord`**: Raw model outputs and human reviews are stored as append-only records with SHA-256 digests and reviewer pseudonyms.

---

## 3. Model Implementations and Experimental Controls

### 3.1 Model 1 — VulnForest (`src/aipt/train_forest.py`)
- **Feature Engineering**: Uses `sklearn.compose.ColumnTransformer` (`build_shared_preprocessor` in `src/aipt/features.py`) combining median numeric imputation, `OneHotEncoder(handle_unknown="ignore")`, and bounded `TfidfVectorizer(max_features=512, ngram_range=(1, 2))` fit **strictly on training observations**.
- **Training & Masking**: Trains one binary `RandomForestClassifier` (`n_estimators=200`, `max_depth=20`, `min_samples_split=5`, `class_weight="balanced"`, `seed=42`) per CWE class, masking out `LabelState.UNKNOWN` observations. Classes lacking both positive and negative training examples abstain cleanly (`abstain_classes`).
- **Tuning, Calibration & Explainability**: Tunes `n_estimators` and `max_depth` on the grouped validation split, applies `CalibratedClassifierCV` only when sufficient validation samples exist, freezes validation-selected thresholds before test evaluation, and exports `sklearn.inspection.permutation_importance` (`permutation_importance.json`).
- **Artifact Integrity**: Persists `vuln_forest.joblib` and verifies `pipeline_sha256` before `joblib.load()` (`UntrustedArtifactError` on tampering).

### 3.2 Model 2 — VulnNeural (`src/aipt/train_neural.py`)
- **Architecture**: PyTorch multi-label MLP (`VulnMLP`: `input -> Linear(128) -> ReLU -> Dropout(0.2) -> Linear(64) -> ReLU -> Dropout(0.2) -> Linear(K)`) consuming the exact same eligible feature space and grouped split as VulnForest (with `StandardScaler` fit on training data only).
- **Masked Loss & Optimization**: Uses `masked_bce_with_logits_loss` so `UNKNOWN` labels contribute zero gradient, optional training-only `pos_weight`, `AdamW(lr=0.001, weight_decay=1e-4)`, `batch_size=32`, `max_epochs=100`, and early stopping (`patience=10`) on validation loss.
- **Reproducibility & Resource Logging**: Defaults to CPU (`device="cpu"` with optional CUDA), records `wall_seconds`, `peak_cpu_memory_mb`, `learning_curves`, `feature_names`, and exports SHA-256-verified `vuln_neural.pt` (`weights_only=True`), `preprocessor.joblib`, and `vuln_neural.joblib`.

### 3.3 Model 3 — VulnReason (`src/aipt/rag.py`, `src/aipt/inference.py`)
- **Defensive Corpus Isolation**: `build_faiss_index` indexes versioned public CWE/NVD/OWASP defensive documents (`chunk_size_chars=800`, `chunk_overlap_chars=120`, `top_k=5`) while explicitly rejecting any file matching `ground_truth`, `answer_key`, `manual_report`, or `labels` (`CorpusIsolationError`). Uses FAISS `IndexFlatIP` with an exact L2-normalized NumPy inner-product fallback (`numpy_flat_ip_fallback`) when the host `_swigfaiss` DLL fails to initialize.
- **Loopback-Only Structured Inference**: `OllamaLocalTransport` connects exclusively to `127.0.0.1:11434` (`qwen2.5:7b-instruct`, `temperature=0.0`, `format="json"`, no tools) and logs `model_digest` and `PRETRAINED_CONTAMINATION_RISK`.
- **Prompt Injection Defense & Citation Validation**: Wraps evidence and retrieved chunks in `<UNTRUSTED_EVIDENCE>` and `<UNTRUSTED_REFERENCE>` delimiters, validates `RAGResponseSchema`, rejects any cited `evidence_id` or `retrieved_doc_id` not present in the supplied context, preserves invalid outputs, keeps `confidence=None`, and supports `--retrieval-off` ablation.

### 3.4 Secondary Control — DeterministicRuleBaseline (`src/aipt/features.py`)
A non-AI rule-based control checks explicit structural and lexical patterns (e.g., `uses_prepared_stmt=False` with SQL keywords) and abstains when no rule matches.

---

## 4. Canonical Matching Repair, Evaluation Semantics, and Statistical Design

### 4.1 Phase 1 Root-Cause Analysis (`docs/PHASE1_RCA.md`)
Initial synthetic smoke tests produced `TP=0` across all methods. A deterministic diagnostic tool (`src/aipt/diagnose.py`, `aipt diagnose`) identified the exact root cause:
1. Observation-level predictors hardcoded `component=obs.source` and `location=obs.snapshot_id` (`11/11` component and location mismatches against `synthetic_ground_truth.json`).
2. `evaluate_findings` previously classified unmatched predictions as `FP` instead of `pending_review`.
3. `coverage` previously divided `(tp + fp + unknown_matched)` by `(present + absent)`, exceeding `1.0` (`1.1` for VulnForest, `3.0` for VulnNeural).

### 4.2 Repaired Evaluation Semantics (`src/aipt/evaluate.py`, `src/aipt/statistics.py`)
- **Adjudication**: Only predictions matching `confirmed_absent` count as `FP`; unmatched predictions are tracked as `pending_review`.
- **Bounded Metrics**: Ground-truth detection `coverage = TP / confirmed_present_total` is strictly bounded in `[0, 1]`; `candidate_output_rate = unique_predictions / observations` is reported separately; `candidate_precision_lower_bound = TP / (TP + FP + pending_review)` is reported alongside adjudicated `precision`. Undefined denominators return `null`.
- **RQ2 Novelty**: Separates `candidate_novelty_count`, `verified_additional_count`, `pending_novelty_count`, and `false_additional_count`.
- **Statistics**: `target_cluster_bootstrap_ci` resamples by independent target family (never by repeated seeds), `holm_bonferroni` adjusts multiple comparisons, `cohens_kappa` measures inter-rater agreement, and `paired_comparison` refuses significance p-values when `n < 6` independent groups (`exploratory_only`).

---

## 5. Security, Laboratory Isolation, and Backend Architecture

- **Fail-Closed RBAC (`backend/auth.py`)**: Uses constant-time `hmac.compare_digest` over SHA-256 token digests, rejects missing configuration (`503`) and weak default tokens (`403`), and restricts `/ground-truth` and `/experiments/{id}/metrics|export` from `analyst` tokens.
- **Unified Run Orchestration (`backend/runner.py`, `backend/routes/runs.py`)**: Executes `rule_baseline`, `vuln_forest`, `vuln_neural`, and `vuln_reason` through a common lifecycle (`queued -> running -> completed|failed|cancelled|abstained`) with SHA-256/split-hash pre-checks, idempotency keys, and cancellation.
- **Laboratory Safety (`src/aipt/safety.py`, `src/aipt/adapters.py`)**: Enforces RFC1918/loopback lab allowlists (`LabScopePolicy`), a global `AIPT_KILL_SWITCH=1` halt, and offline-only Nmap XML / OWASP ZAP JSON parsing (stripping scanner verdicts from model inputs).
- **Dashboard (`frontend/src/App.tsx`)**: Dark-theme React/TypeScript UI (`#10151D` / `#1B2430` / `#38BDF8`) with no hardcoded tokens, live `/health/dependencies` status, synthetic fixture warnings, interactive experiment/run execution, and blinded review submission.

---

## 6. Software Verification Results

All automated checks below were executed after the final code edits:

| Check | Command | Actual Outcome |
| :--- | :--- | :--- |
| **Full Python Test Suite** | `pytest -v` (with `BypassSandbox: true` for Windows `TestClient` loopback socketpairs) | **51 passed, 1 warning in 131.10s** (exit `0`) |
| **BlogHub 5-Seed Benchmark & Reporting** | `python scripts/run_bloghub_experiment.py` | **15 runs, 39 charts (PNG/SVG/PDF), 16 reports** (`SYNTHETIC_SMOKE_ONLY`, exit `0`) |
| **Frontend Typecheck & Build** | `cd frontend && npm.cmd run build` (`tsc -b && vite build`) | **32 modules transformed, built in 830ms** (exit `0`) |
| **Canonical Mismatch Diagnostic** | `python -m aipt.cli diagnose --findings results/synthetic_smoke/... --ground-truth data/fixtures/synthetic_ground_truth.json` | Confirmed `exact_matches=0`, `component=11`, `location=11` in legacy output |
| **Repaired Synthetic Smoke Pipeline** | `import -> split -> train --model forest -> predict -> export_results.py` | `vuln_forest`: `tp=2, fp=2, fn=4, pending_review=7, coverage=0.333333`; `rule_baseline`: `tp=6, fp=0, fn=0, coverage=1.0` |
| **CI Workflow** | `.github/workflows/ci.yml` | Added for GitHub Actions (unit/integration/security, Alembic SQLite migration, frontend build, synthetic smoke) |

---

## 7. Limitations, Unresolved Blockers, and Operator Next Steps

In accordance with academic integrity requirements, the following items are **not** completed and require host/operator execution:

1. **Git / GitHub Push**: `git` is not installed on this Windows host; creating a feature branch and opening a PR to `https://github.com/AnandBinuArjun/tarun-repo` is blocked until Git for Windows is installed.
2. **PostgreSQL 16 Live Verification**: Neither `docker` nor a local PostgreSQL server is installed on this host; Alembic migrations are verified on SQLite, while PostgreSQL 16 verification requires `docker compose up -d postgres && alembic upgrade head`.
3. **Live Ollama `VulnReason` Inference**: `ollama` is not installed on this host; `VulnReason` was verified with `StubLocalTransport` and honest offline abstention, not live `qwen2.5:7b-instruct` generation.
4. **Real Laboratory Experiments & Human Trials**: Provisioning isolated host-only VMs (DVWA, Juice Shop, WebGoat), collecting real observations (`is_synthetic=false`), conducting timed manual assessments, and completing blinded human adjudications remain pending operator execution per `docs/EXPERIMENT_CHECKLIST.md` and `docs/DISSERTATION_RESULT_TEMPLATE.md`.

---

## 8. Repository Artefact Index
- Core ML & Pipeline: `src/aipt/{schemas,ingest,split,features,train_forest,train_neural,rag,inference,evaluate,statistics,diagnose,safety,adapters,cli}.py`
- Backend & Migrations: `backend/{main,db,models,auth,runner}.py`, `backend/routes/`, `migrations/`
- Frontend: `frontend/src/{App.tsx,index.css,api/client.ts}`
- Documentation & Protocols: `docs/{REPOSITORY_GAP_AUDIT,IMPLEMENTATION_PLAN,PHASE1_RCA,LAB_PROTOCOL,DATASET_CARD,ASSESSOR_PROTOCOL,TEST_MATRIX,EXPERIMENT_CHECKLIST,DISSERTATION_RESULT_TEMPLATE,COMPLETION_REPORT,ACADEMIC_PROJECT_REPORT}.md`
- Tests: `tests/{unit,integration,security}/` (42 tests)

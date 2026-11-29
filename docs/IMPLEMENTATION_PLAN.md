# AIPT-RF Completion Implementation Plan

## Phase 0 — Baseline Inspection & Plan (Current)
- Record environment/toolchain availability (`git`, `docker`, `ollama`, `python`, `node`).
- Document all gaps in `docs/REPOSITORY_GAP_AUDIT.md`.

## Phase 1 — Repair Canonical Matching & Evaluation (P0)
- **Diagnostic tool**: `src/aipt/diagnose.py` (CLI `aipt diagnose`) printing side-by-side prediction vs ground-truth fields (`target_alias`, `snapshot_id`, `component`, `location`, `cwe`) to prove root cause of `TP=0`.
- **Canonical Identity v2** (`src/aipt/schemas.py`): Add `CanonicalIdentityV2` with `schema_version="2.0.0"`, normalized `target_alias`, `snapshot_id`, `component`, `location`, `vulnerability_family` (`CWE`), `location_aliases`, and provenance (`source_observation_ids`).
- **Component/Location Propagation** (`src/aipt/features.py`, `src/aipt/train_forest.py`, `src/aipt/train_neural.py`, `src/aipt/ingest.py`, `scripts/generate_synthetic_fixtures.py`): Carry non-leaky `component` and `location` metadata in `Observation` / `structured_features` (without leaking labels) so observation-level predictors emit valid canonical locations matching the observation's target component/location.
- **Adjudication & Metrics** (`src/aipt/evaluate.py`):
  - Separate `confirmed_present` (`TP`), `confirmed_absent` (`FP`), `pending_review`, `disputed`, `unassessable`/`unknown`.
  - Unmatched predictions are `pending_review`, **never** automatically `FP`.
  - Fix `coverage = TP / total_confirmed_present` bounded in `[0, 1]`; add `candidate_output_rate = predictions / observations`.
  - Implement 1-to-1 matching & deduplication; separate RQ2 `candidate_novelty`, `verified_novelty`, and `pending_novelty`.
  - Add invariant/property tests in `tests/unit/test_evaluation_invariants.py`.

## Phase 2 — Secure & Validate Runtime Environment (P0/P1)
- Remove hardcoded fallback tokens in `backend/auth.py` and `frontend/src/App.tsx`; fail closed if env tokens are absent; use `hmac.compare_digest` over SHA-256 token digests.
- Add experiment/dataset scoping, audit logging on sensitive reads/writes, rate limiting, and `/health/dependencies` endpoint checking DB, disk, model artifacts, and Ollama.
- Add `.github/workflows/ci.yml` for pytest, security checks, frontend typecheck/build, and synthetic smoke test.

## Phase 3 — Integrate Complete Model Execution (P0/P1)
- Add unified background run executor & job lifecycle (`queued -> running -> completed|failed|cancelled|abstained`) in `backend/runner.py` + `backend/routes/runs.py` supporting `rule_baseline`, `vuln_forest`, `vuln_neural`, and `vuln_reason` (with artifact hash/schema/split verification before inference).

## Phases 4–5 — Lab, Manual Baseline & Adjudication Protocols (P0)
- Add offline evidence importers (Nmap XML, OWASP ZAP JSON, HTTP traces, app logs) in `src/aipt/adapters.py` with lab allowlist & kill-switch guards (`src/aipt/safety.py`).
- Add `docs/LAB_PROTOCOL.md`, `docs/DATASET_CARD.md`, `docs/ASSESSOR_PROTOCOL.md`, `docs/ADJUDICATION_PROTOCOL.md`, blinded review randomization, and inter-rater agreement (Cohen's kappa) in `src/aipt/statistics.py`.

## Phases 6–8 — Statistics, Full UI, QA & Completion Report (P1/P2)
- Upgrade `scripts/export_results.py` with RQ1/RQ2/RQ3 tables, target-cluster CIs, synthetic/real watermarks, and provenance checks.
- Complete interactive pages in `frontend/src/App.tsx` and `frontend/src/api/client.ts` (no hardcoded tokens, full review/experiment/run/export flows).
- Update `README.md`, `IMPLEMENTATION_PROGRESS.md`, `docs/TEST_MATRIX.md`, `docs/EXPERIMENT_CHECKLIST.md`, `docs/DISSERTATION_RESULT_TEMPLATE.md`, and `docs/COMPLETION_REPORT.md`.

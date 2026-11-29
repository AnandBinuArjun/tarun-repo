# Phase 1 Root-Cause Analysis: Canonical Key Mismatch & Evaluation Semantics

**Date**: 2026-11-29  
**Note**: All numbers below are from synthetic smoke-test fixtures (`data/fixtures/`), not real laboratory experiments.

## 1. Root Cause of Historical `TP=0`
Running `python -m aipt.cli diagnose` against `results/synthetic_smoke/predictions/findings_4086ac51-9e6b-48fd-9da1-906e29450b14.json` and `data/fixtures/synthetic_ground_truth.json` showed:
- `total_findings`: 11
- `exact_matches`: 0
- `mismatch_counts`: `target_alias: 0`, `snapshot_id: 0`, `component: 11`, `location: 11`, `cwe: 7`

**Root causes**:
1. Observation-level predictors (`train_forest.py`, `train_neural.py`, `features.py`) hardcoded `component=obs.source` and `location=obs.snapshot_id` when constructing `Finding`s, while `GroundTruthRecord` used target component/endpoint names (e.g., `sqli_module`, `/vulnerabilities/sqli/source/low.php`).
2. `evaluate.py` previously classified any unmatched prediction as `FP`, instead of `pending_review`.
3. `evaluate.py` previously computed `coverage = (tp + fp + unknown_matched) / (present + absent)`, which exceeded `1.0` (`1.1` for forest, `3.0` for neural).

## 2. Repairs Implemented
- Added `CanonicalIdentityV2` (`identity_version="2.0.0"`), `normalize_location`, `normalize_cwe`, and `AdjudicationState` (`confirmed_present`, `confirmed_absent`, `pending_review`, `disputed`, `unassessable`) in `src/aipt/schemas.py`.
- Updated `evaluate_findings` in `src/aipt/evaluate.py` to enforce 1-to-1 matching, classify unmatched predictions as `pending_review` (never `FP`), bound `coverage = TP / confirmed_present_total` in `[0, 1]`, and separate `candidate_output_rate = predictions / observations`.
- Updated `compute_rq2_additional_findings` to separate `candidate_novelty`, `verified_novelty`, `pending_novelty`, and `false_additional_findings`.
- Propagated non-leaky `component` and `location` metadata from `Observation.structured_features` into `Finding` outputs in `features.py`, `train_forest.py`, `train_neural.py`, and `scripts/generate_synthetic_fixtures.py` (without exposing labels to model features).

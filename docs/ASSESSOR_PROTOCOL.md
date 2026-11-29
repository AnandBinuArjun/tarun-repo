# Manual Assessor & Adjudication Protocols

## Assessor Protocol
1. Assessor reviews the exact frozen observation batch (`data/processed/observations.json`) under a fixed time budget (`1800s` per target in `configs/experiment.yaml`) without AI outputs or ground truth.
2. Record `assessor_id`, `expertise_level`, `time_budget_seconds`, `active_seconds`, `elapsed_seconds`, `evidence_ids`, `cwe`, `location`, and `rationale` via `ManualBaselineSubmission`.
3. Submit and lock baseline (`locked=true`) via `aipt manual-import` before inspecting any AI output.

## Blinded Adjudication Protocol
1. Reviewers inspect findings via `GET /runs/{id}/findings` with `Reviewer` role (`model_identity: "blinded"`).
2. Reviewers record `confirmed`, `rejected`, or `unknown` with mandatory `rationale`, `evidence_ids`, and `active_seconds` (`POST /findings/{id}/reviews`).
3. Disagreements are resolved by a second adjudicator; inter-rater agreement is computed via `cohens_kappa` in `src/aipt/statistics.py`.

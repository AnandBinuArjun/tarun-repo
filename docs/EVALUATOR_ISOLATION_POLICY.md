# Evaluator Isolation Policy (Task 04)

- **Status**: `VERIFIED`

## Data Classification
1. **Public research documentation**: `README.md`, `ARCHITECTURE.md`, `docs/*.md`, non-target CWE reference material (`data/fixtures/synthetic_knowledge/`).
2. **Approved model input evidence**: Sanitised HTTP/log/adapter observations (`Observation` records without scanner alert titles or ground-truth labels).
3. **Training labels**: `LabelRecord` entries restricted strictly to the training split partition.
4. **Held-out test evidence**: Frozen test partition observations evaluated only after training/validation threshold selection completes.
5. **Evaluator-private ground truth**: `GroundTruthRecord` vault (`backend/routes/ground_truth.py`, restricted to `Role.EVALUATOR`).
6. **Historical answer keys**: BlogHub historical reports, `verifier.py`, `v01`–`v10` scripts, and `bloghub-lab-master/source/` annotations (blocked by `FORBIDDEN_CORPUS_PATTERNS` in `src/aipt/rag.py`).
7. **Human verification records**: `ReviewORM` blinded verdicts (`backend/routes/reviews.py`, restricted to `Role.REVIEWER` / `Role.EVALUATOR`).

## Enforcement Controls
- `src/aipt/rag.py` blocks indexing of any file matching `FORBIDDEN_CORPUS_PATTERNS` (`ground_truth`, `labels`, `manual`, `historical`, `verifier`, `evaluator_private`, `bloghub-lab-master/source`, `v01`, etc.).
- `backend/auth.py` enforces role-based access control separating `analyst`, `reviewer`, and `evaluator` tokens.

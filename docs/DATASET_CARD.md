# Dataset Card — AIPT-RF

## Dataset Segregation
1. **Synthetic Smoke Fixtures** (`data/fixtures/`): Strictly for CI and software smoke tests. Clearly marked `is_synthetic=true`.
2. **Real Laboratory Evidence** (`data/raw/` -> `data/processed/`): Sanitised observations exported from isolated host-only VMs (`is_synthetic=false`). **Pending operator collection.**

## Leakage Prevention
- Ground truth (`ground_truth` table / `synthetic_ground_truth.json`) is never passed to model training, feature pipelines, or RAG indexing.
- `src/aipt/rag.py` rejects any file matching `ground_truth`, `answer_key`, `manual_report`, or `labels`.
- `src/aipt/split.py` enforces disjoint `family_id` group splits and cross-split normalized text deduplication.

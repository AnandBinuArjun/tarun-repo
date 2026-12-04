# Provenance Audit (Phase 4)

- **Status**: `VERIFIED`
- **Authoritative Provenance Source**: `execute_bloghub_workflow()` returns `mode` and `provenance` (`SYNTHETIC_SMOKE_ONLY`, `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`, or `REAL_BLOGHUB_EXPERIMENT`) derived from validated records and execution mode — never from filenames (`"synthetic" in str(...).lower()` removed from `scripts/run_bloghub_experiment.py`).
- **Mode Separation**: `real_bloghub` and `final_comparison` require explicit input paths, `runtime_containment_verified == true`, zero `is_synthetic` observations, and non-empty held-out test partitions.

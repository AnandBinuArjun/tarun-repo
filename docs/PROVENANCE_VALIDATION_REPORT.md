# Provenance Validation Report

- **Status**: `VERIFIED`
- `src/aipt/report_source.py` refuses missing/mismatched `mode`, `experiment_id`, `provenance`, synthetic datasets in real modes, unverified `runtime_containment_verified`, or missing locked manual baseline / reviews in `final_comparison`.
- `src/aipt/report_generator.py` refuses caller `is_synthetic=False` overrides on synthetic modes.
- `scripts/generate_final_report.py` preserves recorded `preflight` and `lab_manifest` without overwriting from the regeneration host.

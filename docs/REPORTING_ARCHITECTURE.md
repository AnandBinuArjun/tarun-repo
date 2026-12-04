# Reporting Architecture (Phase 19)

- **Authoritative Source Selector**: `src/aipt/report_source.py` (`validate_manifest_provenance`, `load_validated_experiment_source`, `write_report_index`).
- **Directory Isolation**:
  - `results/synthetic_smoke/` (`SYNTHETIC_SMOKE_ONLY`)
  - `results/demo_study/` (`SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`)
  - `results/real_bloghub/` (`REAL_BLOGHUB_EXPERIMENT`)
  - `results/final_comparison/` (`REAL_BLOGHUB_EXPERIMENT`)
- **Root Index**: `results/REPORT_INDEX.md` and non-ambiguous `results/FINAL_RESEARCH_REPORT.md`.

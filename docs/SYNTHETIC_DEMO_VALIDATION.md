# Synthetic Demo Validation

- **Status**: `VERIFIED`
- **Generator**: `scripts/generate_demo_study.py --out results/demo_study --seed 42 --scenarios 20`
- **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`
- **Artifacts Generated**: `summary.json`, `findings.json`, `reviews.json`, `summary.csv`, `demo_results.xlsx`, `charts/demo_f1_comparison.png`, `DEMO_STUDY_REPORT.pdf`, `DEMO_STUDY_REPORT.md`, `manifest.json` (with SHA-256 hashes of all generated artifacts).
- **Regression Test**: `tests/research/test_modes_and_demo.py::test_generate_demo_study_coherence_and_watermarks` (`PASSED`).

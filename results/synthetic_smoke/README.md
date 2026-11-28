# Synthetic Smoke-Test Results

> **WARNING**: All files in this directory were generated from **synthetic smoke-test fixtures** (`data/fixtures/`), **NOT** real laboratory targets or human assessment trials.

## Contents
- `evaluation_summary.json` / `evaluation_summary.csv`: Aggregated metrics across `vuln_forest`, `vuln_neural`, `vuln_reason`, and `rule_baseline`.
- `predictions/`: Immutable `run_*.json`, `raw_*.json`, and deduplicated `findings_*.json` for each run.
- `manifests/`: Model and corpus manifests (`vuln_forest_manifest.json`, `vuln_forest_permutation_importance.json`, `vuln_neural_manifest.json`, `vuln_reason_corpus_manifest.json`).

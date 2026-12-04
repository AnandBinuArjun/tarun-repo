# Experiment Reporting Root-Cause Analysis (Phase 1)

## 1. Identified Root Causes
1. **Caller-Controlled Provenance Override (`src/aipt/report_generator.py`)**: `generate_all_reports(..., is_synthetic: bool = True)` previously accepted a caller boolean override rather than validating the authoritative `experiment_manifest.json` / `provenance` record.
2. **Environment & Lab Overwrite on Regeneration (`scripts/generate_final_report.py`)**: `generate_final_report.py` previously re-ran `run_preflight()` and `prepare_lab_manifests()` on the regeneration host, overwriting the original experiment's recorded environment and laboratory snapshot, and passed `is_synthetic=any(r.get("is_synthetic") for r in runs)` which evaluated to `False` when run rows omitted `is_synthetic`.
3. **Demo-Coupled Academic Generator (`scripts/generate_academic_deliverables.py`)**: Previously hardcoded to `results/demo_study/` without `--experiment-id`, `--manifest`, `--output-dir`, `--format`, or `--validate-only`.
4. **Ambiguous Root Reports (`results/`)**: `results/FINAL_RESEARCH_REPORT.md` and `results/summary.json` mixed historical `synthetic_smoke` runs at the root without an explicit `results/REPORT_INDEX.md` separating `synthetic_smoke`, `demo_study`, `real_bloghub`, and `final_comparison`.
5. **Missing Real Laboratory Inputs**: `docker` (`runtime_containment_verified == false`), `ollama` (`127.0.0.1:11434`), real BlogHub observations, locked human manual baseline, and blinded human reviews are unavailable on this host (`BLOCKED / HUMAN_ACTION_REQUIRED`).

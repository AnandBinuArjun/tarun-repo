# Latest Repository Audit (Phase 1 & Phase 14)

- **Branch**: `feat/aipt-rf-master-completion`
- **Previous CI Reference**: [run 47326858403](https://github.com/AnandBinuArjun/tarun-repo/actions/runs/47326858403) (`python-tests` & `frontend-build` `completed / success` on commit `f00d9b6`).
- **Resolved Engineering Defects**:
  1. Portable `tmp_path` SQLite + compose fixtures in `tests/unit/test_bloghub_migration.py`.
  2. PostgreSQL 16 Alembic migrations + integration tests in `.github/workflows/ci.yml`.
  3. First-class 4-mode execution (`synthetic_smoke`, `synthetic_demo`, `real_bloghub`, `final_comparison`) in `src/aipt/experiment_runner.py`, `scripts/run_bloghub_experiment.py`, and `scripts/run_all_models.py`.
  4. `runtime_containment_verified` hard gate for real modes (no fallback to static `containment_ok`).
  5. Dynamic manual baseline and review adjudication rendering in `src/aipt/report_generator.py` (no hardcoded pending when locked data exists; failed LLM connection time never reported as successful inference duration).
  6. Isolated `scripts/generate_demo_study.py` generator (`SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`) and frontend Demo Mode UI.
  7. Timed manual assessment API (`backend/routes/manual.py`) with start/pause/resume/finish, locking, and SHA-256 hashing.

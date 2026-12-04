# Testing & Quality Assurance Guide

## Table of Contents

- [1. Test Suites](#1-test-suites)
- [2. Execution Commands](#2-execution-commands)
- [3. Observed Outcomes](#3-observed-outcomes)

## 1. Test Suites

Tests span `tests/unit/`, `tests/integration/`, `tests/security/`, and `tests/research/` (including leakage regression, 4-mode enforcement, and academic deliverable validation).

## 2. Execution Commands

```bash
pytest -v
cd frontend && npm.cmd run build
```

## 3. Observed Outcomes

- **Pytest**: `65/65` passed in `110.0s` (`0` failed, `0` skipped).
- **Frontend**: `tsc -b && vite build` passed (`32` modules in `734ms`).
- **CI**: GitHub Actions `.github/workflows/ci.yml` validates SQLite & PostgreSQL 16 Alembic migrations, PostgreSQL integration tests, full `pytest -v`, smoke pipeline, and frontend build.

## Related Documentation

- `docs/FINAL_TEST_REPORT.md`
- `docs/CI_VALIDATION_REPORT.md`

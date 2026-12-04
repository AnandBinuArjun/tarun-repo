# Changelog

## Table of Contents

- [1. Unreleased / feat/aipt-rf-master-completion](#1-unreleased--feataipt-rf-master-completion)
- [2. Initial Release (v0.1.0)](#2-initial-release-v010)

## 1. Unreleased / feat/aipt-rf-master-completion

- Added 4 execution modes (`synthetic_smoke`, `synthetic_demo`, `real_bloghub`, `final_comparison`).
- Enforced `runtime_containment_verified` hard gate and stripped ZAP alert-name leakage.
- Added timed manual assessment API (`backend/routes/manual.py`), OS RSS tracking, LLM error taxonomy, and PostgreSQL 16 CI migrations/tests.
- Added `scripts/generate_demo_study.py`, 15 architecture diagrams, 25 charts, 4 pentest PDFs, academic MD/DOCX/PDF, 25-slide PPTX, and 100+ Viva Q&As.

## 2. Initial Release (v0.1.0)

- Core `src/aipt/` pipeline, FastAPI backend, Alembic migrations, React dashboard, and synthetic smoke suite.

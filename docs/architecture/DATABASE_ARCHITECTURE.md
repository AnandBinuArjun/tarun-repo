# Database Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

14-table relational schema (`backend/models.py`) managed by Alembic (`migrations/versions/7146fbc5ec2f_initial.py`) supporting PostgreSQL 16 & SQLite.

## 2. Architecture Diagram

```mermaid
erDiagram
  TARGETS ||--o{ SNAPSHOTS : has
  SNAPSHOTS ||--o{ OBSERVATIONS : contains
  DATASET_VERSIONS ||--o{ EXPERIMENTS : defines
  EXPERIMENTS ||--o{ RUNS : executes
  RUNS ||--o{ FINDINGS : produces
  FINDINGS ||--o{ REVIEWS : receives
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/16_database_er_diagram.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/16_database_er_diagram.mmd`

# FastAPI Backend Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

`backend/main.py` routers (`observations`, `experiments`, `models`, `runs`, `reviews`, `ground_truth`, `lab`, `manual`) with SQLAlchemy ORM & RBAC.

## 2. Architecture Diagram

```mermaid
flowchart TD
  REQ[HTTP Request + Bearer Token] --> RBAC[Role Check]
  RBAC --> R1[/observations /lab /models]
  RBAC --> R2[/experiments /runs /manual]
  RBAC --> R3[/reviews /ground-truth]
  R1 & R2 & R3 --> ORM[SQLAlchemy + Alembic]
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/17_backend_api_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/17_backend_api_architecture.mmd`

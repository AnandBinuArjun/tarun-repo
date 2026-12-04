# System Architecture Overview

## Table of Contents

- [1. High-Level Architecture](#1-high-level-architecture)
- [2. Laboratory Topology & Data Flow](#2-laboratory-topology-&-data-flow)
- [3. Backend, Frontend & Database](#3-backend-frontend-&-database)
- [4. AI Models, RAG & Security Boundaries](#4-ai-models-rag-&-security-boundaries)

## 1. High-Level Architecture

Implemented across `src/aipt/` (core ML/RAG/evaluation), `backend/` (FastAPI + SQLAlchemy), `migrations/` (Alembic), and `frontend/` (React/TypeScript).

```mermaid
flowchart LR
  Lab[BlogHub 127.0.0.1:5001] --> Core[src/aipt Pipeline]
  Core --> API[backend/ FastAPI 8000]
  API --> DB[(PostgreSQL 16 / SQLite)]
  API --> UI[frontend/ React 5173]
```

## 2. Laboratory Topology & Data Flow

BlogHub runs on loopback `127.0.0.1:5001` inside an internal Docker network with MailHog, PHPMailer, and internal HTTP services. Evidence flows through SHA-256 verification, secret redaction, and 60/20/20 grouped splits.

## 3. Backend, Frontend & Database

`backend/main.py` mounts `observations`, `experiments`, `models`, `runs`, `reviews`, `ground_truth`, `lab`, and `manual` routers backed by 14 SQLAlchemy tables in `backend/models.py`.

## 4. AI Models, RAG & Security Boundaries

`VulnForest` (`src/aipt/train_forest.py`), `VulnNeural` (`src/aipt/train_neural.py`), and `VulnReason` (`src/aipt/rag.py`, `src/aipt/inference.py`) are strictly isolated from `backend/routes/ground_truth.py` and `FORBIDDEN_CORPUS_PATTERNS`.

## Related Documentation

- `docs/architecture/SYSTEM_ARCHITECTURE.md`
- `docs/architecture/DATABASE_ARCHITECTURE.md`

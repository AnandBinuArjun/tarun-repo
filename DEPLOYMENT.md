# Deployment & Environment Setup Guide

## Table of Contents

- [1. Windows & Linux Setup](#1-windows-&-linux-setup)
- [2. Docker, PostgreSQL & Ollama](#2-docker-postgresql-&-ollama)
- [3. Backend & Frontend Startup](#3-backend-&-frontend-startup)
- [4. Environment Variables](#4-environment-variables)

## 1. Windows & Linux Setup

Requires Python `>=3.11` (tested on `3.12.10`), Node.js `22`, and `pip install -e ".[ml,dev]" "psycopg[binary]"`.

## 2. Docker, PostgreSQL & Ollama

- BlogHub: `docker compose -f bloghub-lab-master/source/docker-compose.yml up -d` (`127.0.0.1:5001`).
- PostgreSQL 16: `SYNC_DATABASE_URL=postgresql://aipt:...@127.0.0.1:5432/aipt_rf` + `alembic upgrade head`.
- Ollama: `ollama serve` (`127.0.0.1:11434`) + `ollama pull qwen2.5:7b-instruct`.

## 3. Backend & Frontend Startup

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
cd frontend && npm run dev
```

## 4. Environment Variables

`SYNC_DATABASE_URL`, `AIPT_ANALYST_TOKEN`, `AIPT_REVIEWER_TOKEN`, `AIPT_EVALUATOR_TOKEN`, `OLLAMA_BASE_URL=http://127.0.0.1:11434`, `AIPT_LAB_ROOT`.

## Related Documentation

- `REPRODUCIBILITY.md`
- `docs/lab/LAB_SETUP.md`

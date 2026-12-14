# Deployment Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Local/VM isolated deployment with PostgreSQL 16, Docker BlogHub, and offline Ollama.

## 2. Architecture Diagram

```mermaid
flowchart TD
  FW[Default-Deny Egress Host] --> DC[Docker BlogHub 127.0.0.1:5001]
  FW --> PY[Python ML + Ollama 127.0.0.1:11434]
  PY --> PG[(PostgreSQL 16)]
  PY --> FE[React UI 127.0.0.1:5173]
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/19_security_trust_boundaries.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/19_security_trust_boundaries.mmd`

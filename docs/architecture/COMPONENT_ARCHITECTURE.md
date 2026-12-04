# Component Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Python package layout under `src/aipt/` (`schemas`, `ingest`, `adapters`, `split`, `features`, `train_forest`, `train_neural`, `rag`, `inference`, `evaluate`, `statistics`, `benchmark`, `experiment_runner`, `report_generator`).

## 2. Architecture Diagram

```mermaid
flowchart TD
  BH[BlogHub Lab 127.0.0.1:5001] --> SAN[Evidence & Sanitisation]
  SAN --> DS[Dataset & Grouped Split]
  DS --> VF[VulnForest]
  DS --> VN[VulnNeural]
  DS --> VR[VulnReason + FAISS + Ollama]
  VF & VN & VR --> API[FastAPI 127.0.0.1:8000]
  HUM[Human Assessor] --> API
  API --> DB[(PostgreSQL / SQLite)]
  API --> UI[React Dashboard 127.0.0.1:5173]
```

Rendered SVG/PNG: `results/demo_study/architecture/01_system_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/demo_study/architecture/01_system_architecture.mmd`

# System Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

End-to-end architecture connecting BlogHub (`127.0.0.1:5001`), `src/aipt/`, `backend/` (`8000`), PostgreSQL 16, Ollama (`11434`), and React (`5173`).

## 2. Architecture Diagram

```mermaid
flowchart TD
  BH[BlogHub Lab 127.0.0.1:5001] --> SAN[Evidence & Sanitisation]
  SAN --> DS[Dataset & Grouped Split]
  DS --> QW[Qwen 2.5 7B]
  DS --> LL[Llama 3.1 8B]
  DS --> VR[VulnReason + FAISS + Ollama]
  VF & VN & VR --> API[FastAPI 127.0.0.1:8000]
  HUM[Human Assessor] --> API
  API --> DB[(PostgreSQL / SQLite)]
  API --> UI[React Dashboard 127.0.0.1:5173]
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/01_complete_system_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/01_complete_system_architecture.mmd`

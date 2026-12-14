# Laboratory Network Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Loopback host bindings (`127.0.0.1:5001`, `8000`, `5173`, `11434`) and internal Docker network isolation with default-deny egress.

## 2. Architecture Diagram

```mermaid
flowchart LR
  Host[127.0.0.1:5001] --> BH[BlogHub Flask + SQLite]
  subgraph InternalNet[Docker Internal Network - No Egress]
    BH --> MH[MailHog]
    BH --> PHP[PHPMailer]
    BH --> INT[Internal HTTP]
  end
  API[FastAPI 127.0.0.1:8000] --> OLL[Ollama 127.0.0.1:11434]
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/03_docker_network_topology.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/03_docker_network_topology.mmd`

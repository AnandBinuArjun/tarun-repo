# Security Boundaries Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Fail-closed runtime containment, evaluator-private ground truth vault, and corpus allowlisting.

## 2. Architecture Diagram

```mermaid
flowchart LR
  RAW[Raw Observations] --> RED[Secret Redaction & SHA256]
  RED --> SPL[60/20/20 Grouped Split]
  SPL --> MOD[Models - No Held-out Labels]
  MOD --> REV[Blinded Human Review]
  GT[(Evaluator Ground Truth)] --> EVAL[Canonical Evaluation]
  REV --> EVAL
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/04_evidence_collection.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/04_evidence_collection.mmd`

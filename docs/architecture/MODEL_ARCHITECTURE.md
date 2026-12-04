# AI Model Architectures

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Comparative design of `VulnForest` (Scikit-learn RF), `VulnNeural` (PyTorch MLP), and `VulnReason` (Ollama Qwen2.5 + FAISS).

## 2. Architecture Diagram

```mermaid
flowchart TD
  TR[Train Split] --> FE[Train-only Preprocessor]
  FE --> FIT[Model Fit]
  VAL[Validation Split] --> CAL[Threshold Calibration]
  FIT --> CAL
  CAL --> ART[SHA-256 Signed Artifact]
  TEST[Held-out Test Split] --> EV[Final Metrics]
  ART --> EV
```

Rendered SVG/PNG: `results/demo_study/architecture/04_model_training_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/demo_study/architecture/04_model_training_architecture.mmd`

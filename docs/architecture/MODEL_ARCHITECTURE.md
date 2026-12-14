# AI Model Architectures

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Comparative LLM-only design of `Qwen 2.5 7B` (`qwen2.5:7b`), `Llama 3.1 8B` (`llama3.1:8b`), and `Mistral 7B` (`mistral:7b`) via local Ollama with shared defensive RAG and deterministic verification (`RULE_VERSION = "1.0.0"`). Legacy `VulnForest` and `VulnNeural` were archived under `archive/legacy_ml_20261214/`.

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

Rendered SVG/PNG: `results/presentation_evaluation/architecture/06_three_llm_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/06_three_llm_architecture.mmd`

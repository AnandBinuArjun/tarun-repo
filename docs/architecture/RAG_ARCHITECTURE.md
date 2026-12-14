# RAG & LLM Architecture

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

`src/aipt/rag.py` (`IndexFlatIP` + NumPy fallback) and `src/aipt/inference.py` (`OllamaLocalTransport`, untrusted delimiters, JSON/citation checks).

## 2. Architecture Diagram

```mermaid
flowchart LR
  COR[CWE Reference Corpus] --> IDX[FAISS IndexFlatIP]
  OBS[Untrusted Observation] --> RET[Top-K Retrieval]
  IDX --> RET
  RET --> PR[Prompt with Untrusted Delimiters]
  PR --> OLL[Ollama Qwen2.5 7B]
  OLL --> VAL[JSON & Citation Validator]
```

Rendered SVG/PNG: `results/presentation_evaluation/architecture/08_rag_architecture.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/presentation_evaluation/architecture/08_rag_architecture.mmd`

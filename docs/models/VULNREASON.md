# VulnReason — Local LLM Family with Shared RAG

## Table of Contents
- [1. Architecture & Active Models](#1-architecture--active-models)
- [2. Presentation Evaluation Metrics (RAG-On, 5-Seed Mean)](#2-presentation-evaluation-metrics-rag-on-5-seed-mean)
- [3. Live Runtime Status](#3-live-runtime-status)
- [4. Related Documentation](#4-related-documentation)

## 1. Architecture & Active Models
The active `VulnReason` family consists of three independent local Ollama models (`http://127.0.0.1:11434`, sequential execution, zero external network access) paired with shared defensive RAG (`configs/rag.yaml`) and post-inference deterministic verification (`src/aipt/verification/engine.py`, `RULE_VERSION = "1.0.0"`):

- **Qwen 2.5 7B** (`vulnreason_qwen` / `qwen2.5:7b` — `src/aipt/models/qwen.py`)
- **Llama 3.1 8B** (`vulnreason_llama` / `llama3.1:8b` — `src/aipt/models/llama.py`)
- **Mistral 7B** (`vulnreason_mistral` / `mistral:7b` — `src/aipt/models/mistral.py`)

## 2. Presentation Evaluation Metrics (RAG-On, 5-Seed Mean)
> **Provenance**: `SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)` (`results/presentation_evaluation/summary.json`, `llm-presentation-eval-v1`).

| Model | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Inference (s) | Total (s) | Peak RAM (MB) | Tokens/s |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen 2.5 7B | 17.8 | 1.8 | 2.2 | 10.2 | 0.9088 | 0.8900 | 0.8987 | 0.8750 | 22.990 | 673.890 | 5179.24 | 29.890 |
| Llama 3.1 8B | 16.8 | 2.4 | 3.2 | 9.6 | 0.8774 | 0.8400 | 0.8570 | 0.8250 | 27.996 | 725.908 | 5783.18 | 24.754 |
| Mistral 7B | 15.2 | 2.8 | 4.8 | 9.2 | 0.8449 | 0.7600 | 0.8000 | 0.7625 | 20.282 | 762.568 | 4927.16 | 31.192 |

## 3. Live Runtime Status
- **Status**: `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING` (`results/live_experiments/LIVE_STATUS.json`).
- `ollama` is not installed or listening on `127.0.0.1:11434` on this Windows host; live model inference has not been executed here.

## 4. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../../configs/models.yaml](../../configs/models.yaml)

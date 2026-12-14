# Three-LLM Model Comparison

> **Provenance Notice**: All quantitative metrics below originate from `results/presentation_evaluation/summary.json` and carry provenance **`SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`** (`scenario_id: llm-presentation-eval-v1`). Live BlogHub empirical evaluation remains **`BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING`**.

## Table of Contents

- [1. Active Model Suite](#1-active-model-suite)
- [2. Primary Comparative Metrics (RAG-On, 5-Seed Mean)](#2-primary-comparative-metrics-rag-on-5-seed-mean)
- [3. RAG Ablation (On vs Off, 5-Seed Mean)](#3-rag-ablation-on-vs-off-5-seed-mean)
- [4. Additional Verified Vulnerabilities (RQ2) & Timing](#4-additional-verified-vulnerabilities-rq2--timing)
- [5. Related Documentation](#5-related-documentation)

## 1. Active Model Suite

Legacy machine learning models (`VulnForest`, `VulnNeural`) were archived under `archive/legacy_ml_20261214/` in commit `070e772`. All active model configurations are pinned in `configs/models.yaml`, `configs/rag.yaml`, and `configs/verification.yaml`:

- **Qwen 2.5 7B** (`vulnreason_qwen` / `qwen2.5:7b`)
- **Llama 3.1 8B** (`vulnreason_llama` / `llama3.1:8b`)
- **Mistral 7B** (`vulnreason_mistral` / `mistral:7b`)
- **Deterministic Verification Engine** (`src/aipt/verification/engine.py`, `RULE_VERSION = "1.0.0"`)
- **Deterministic Rule Baseline** (`src/aipt/baselines/`)
- **Human Manual Penetration Testing Baseline** (locked baseline before AI comparison)

## 2. Primary Comparative Metrics (RAG-On, 5-Seed Mean)

Dataset: 20 positive vulnerability scenarios + 12 negative controls (`seeds: [42, 101, 202, 303, 404]`).

| Participant | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Specificity | Abstention Rate |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Human Manual Baseline | 15.0 | 1.0 | 5.0 | 11.0 | 0.9375 | 0.7500 | 0.8333 | 0.8125 | 0.9167 | 0.0000 |
| Deterministic Baseline | 8.0 | 4.0 | 12.0 | 8.0 | 0.6667 | 0.4000 | 0.5000 | 0.5000 | 0.6667 | 0.0000 |
| Qwen 2.5 7B | 17.8 | 1.8 | 2.2 | 10.2 | 0.9088 | 0.8900 | 0.8987 | 0.8750 | 0.8500 | 0.0312 |
| Llama 3.1 8B | 16.8 | 2.4 | 3.2 | 9.6 | 0.8774 | 0.8400 | 0.8570 | 0.8250 | 0.8000 | 0.0375 |
| Mistral 7B | 15.2 | 2.8 | 4.8 | 9.2 | 0.8449 | 0.7600 | 0.8000 | 0.7625 | 0.7667 | 0.0375 |

## 3. RAG Ablation (On vs Off, 5-Seed Mean)

| Model | Mode | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Abstention Rate |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen 2.5 7B | RAG On | 17.8 | 1.8 | 2.2 | 10.2 | 0.9088 | 0.8900 | 0.8987 | 0.8750 | 0.0312 |
| Qwen 2.5 7B | RAG Off | 14.4 | 2.8 | 5.6 | 9.2 | 0.8384 | 0.7200 | 0.7743 | 0.7375 | 0.0750 |
| Llama 3.1 8B | RAG On | 16.8 | 2.4 | 3.2 | 9.6 | 0.8774 | 0.8400 | 0.8570 | 0.8250 | 0.0375 |
| Llama 3.1 8B | RAG Off | 14.2 | 4.0 | 5.8 | 8.0 | 0.7823 | 0.7100 | 0.7436 | 0.6938 | 0.0688 |
| Mistral 7B | RAG On | 15.2 | 2.8 | 4.8 | 9.2 | 0.8449 | 0.7600 | 0.8000 | 0.7625 | 0.0375 |
| Mistral 7B | RAG Off | 13.2 | 4.6 | 6.8 | 7.4 | 0.7418 | 0.6600 | 0.6980 | 0.6437 | 0.0500 |

## 4. Additional Verified Vulnerabilities (RQ2) & Timing

Shared preparation time: `10.50 s`; human manual baseline total: `2400.00 s`.

| Model | RQ2 Extra Vulns | Load (s) | RAG (s) | Inference (s) | Det. Verif. (s) | Human Verif. (s) | Total Assessment (s) | Time Saving (%) | Peak RAM (MB) | Tokens/s |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen 2.5 7B | 3 | 4.930 | 0.450 | 22.990 | 0.066 | 645.454 | 684.39 | 71.48% | 5179.24 | 29.890 |
| Llama 3.1 8B | 5 | 6.206 | 0.412 | 27.996 | 0.060 | 691.234 | 736.41 | 69.32% | 5783.18 | 24.754 |
| Mistral 7B | 1 | 4.522 | 0.422 | 20.282 | 0.062 | 737.280 | 773.07 | 67.79% | 4927.16 | 31.192 |

## 5. Related Documentation

- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [../../configs/models.yaml](../../configs/models.yaml)
- [../../results/presentation_evaluation/summary.json](../../results/presentation_evaluation/summary.json)
- [../../deliverables/AIPT_RF_EXPERIMENTAL_COMPARISON.xlsx](../../deliverables/AIPT_RF_EXPERIMENTAL_COMPARISON.xlsx)
- [../FINAL_COMPLETION_REPORT.md](../FINAL_COMPLETION_REPORT.md)

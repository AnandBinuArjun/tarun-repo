# AIPT-RF Complete Academic Report (LLM-Only Architecture)

> **Provenance**: `SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`

## Chapter 1 — Introduction

- LLM-only AIPT-RF evaluation of Qwen 2.5 7B, Llama 3.1 8B, and Mistral 7B on BlogHub (127.0.0.1:5001).

## Chapter 2 — Literature Review

- OWASP WSTG, MITRE CWE, RAG, deterministic verification, and human-in-the-loop assessment.

## Chapter 3 — Research Methodology

- Mode A (Live Laboratory) vs Mode B (Scenario-Based Presentation); 20 positive + 12 negative controls; seeds 42..404.

## Chapter 4 — System Architecture

- 20 architecture diagrams covering BlogHub, Ollama, shared RAG, deterministic verification, and RBAC.

## Chapter 5 — Implementation

- src/aipt/models/, src/aipt/verification/, src/aipt/experiments/llm_runner.py, FastAPI, PostgreSQL 16, React.

## Chapter 6 — Penetration Testing Assessment

- Human F1=0.8333, Deterministic F1=0.5, Qwen F1=0.8987, Llama F1=0.857, Mistral F1=0.8.

## Chapter 7 — Comparative Evaluation

- 35 academic charts, 5-trial distributions, RAG ablation, and resource utilisation.

## Chapter 8 — Research Question Analysis

- RQ2 additional findings beyond manual: {'qwen': 3, 'llama': 5, 'mistral': 1}. RQ3: RAG + deterministic verification + human review eliminate FPs.

## Chapter 9 — Discussion

- Speed-vs-context trade-offs among Qwen 2.5 7B, Llama 3.1 8B, Mistral 7B, and human testers.

## Chapter 10 — Limitations and Future Work

- Single-application BlogHub scope; Ollama/Docker unavailable on current host; live trials pending.

## Chapter 11 — Conclusion

- LLM-only AIPT-RF architecture is implemented, tested, and ready for live Ollama/BlogHub evaluation.

## References (Harvard Style)

- MITRE Corporation (2024) Common Weakness Enumeration (CWE).
- OWASP Foundation (2021) OWASP Web Security Testing Guide v4.2.
- Ollama (2024) Local Large Language Model Runtime Documentation.

# System Architecture Report

> **Evaluation ID**: `eval-llm-20261214-v2`  
> **Provenance**: `SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`  
> **Subtitle**: 22 LLM-Only Architecture Diagrams

## Architecture Summary

BlogHub isolated laboratory -> Evidence ingestion/sanitisation -> Frozen dataset + shared RAG -> Qwen 2.5 7B / Llama 3.1 8B / Mistral 7B -> Deterministic verification (v1.0.0) -> Blinded human adjudication -> Evaluation & reporting.

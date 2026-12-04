# Comparative Evaluation of AI-Assisted and Human Penetration Testing in a Controlled Web Application Environment

> **Data Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`


---

# Chapter 1 — Introduction

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Background, problem statement, research motivation, aims, objectives, RQ1–RQ3, and BlogHub scope.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 2 — Literature Review

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Reviews traditional penetration testing (OWASP WSTG, PTES), Random Forests (Breiman, 2001), deep learning, LLMs, and RAG, identifying reproducibility and leakage gaps.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 3 — Research Methodology

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Four experimental conditions on equivalent frozen evidence, Canonical Identity v2 matching, and blinded human verification.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 4 — System Architecture

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

BlogHub (`127.0.0.1:5001`), FastAPI (`8000`), PostgreSQL 16, React (`5173`), Ollama (`11434`), and RBAC security boundaries.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 5 — Implementation

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Details `src/aipt/`, `backend/routes/manual.py`, `scripts/generate_demo_study.py`, and CI validation.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 6 — Experimental Setup

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Trial seeds `[42, 101, 202, 303, 404]`, `20` planted demo vulnerabilities, `12` control scenarios, and `time.perf_counter_ns()` timing.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 7 — Penetration Testing Results

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

| Metric | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| TP | 14 | 15.2 | 15.8 | 16.2 |
| FP | 1 | 2.4 | 3.2 | 1.2 |
| FN | 6 | 4.8 | 4.2 | 3.8 |
| Precision | 0.9333 | 0.864 | 0.8329 | 0.9344 |
| Recall | 0.7 | 0.76 | 0.79 | 0.81 |
| F1 Score | 0.8 | 0.8074 | 0.8094 | 0.8661 |
| Accuracy | 0.7812 | 0.775 | 0.7687 | 0.8438 |

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 8 — Comparative Analysis

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

| Assessment phase | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| Shared evidence acquisition (s) | 380.0 | 12.5 | 12.5 | 12.5 |
| Model training (s) | 0.0 | 0.3531 | 3.391 | 0.0 |
| Inference / analysis (s) | 1590.0 | 0.1276 | 0.299 | 25.5986 |
| Human verification / reporting (s) | 170.0 | 936.96 | 1148.16 | 811.0 |
| Total workflow duration (s) | 2140.0 | 949.94 | 1164.35 | 849.1 |
| Time saving vs Human (%) | 0.0% | 55.61% | 45.59% | 60.32% |

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 9 — Research Discussion

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Detailed RQ1, RQ2, and RQ3 discussion distinguishing evidence analysis from full interactive penetration testing.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 10 — Limitations and Threats to Validity

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Single-target BlogHub scope, synthetic demo provenance, and host Docker/Ollama blockers.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# Chapter 11 — Conclusion

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

Summarises engineering achievements, demonstration readiness, and steps to complete live empirical trials.

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.


---

# References (Harvard Style)

- Breiman, L. (2001) 'Random Forests', *Machine Learning*, 45(1), pp. 5-32.
- MITRE Corporation (2024) *Common Weakness Enumeration (CWE)*.
- OWASP Foundation (2021) *OWASP Web Security Testing Guide v4.2*.


---

# Appendix A — System Architecture Diagrams

15 Mermaid + SVG + PNG diagrams in `results/demo_study/architecture/`.


---

# Appendix B — Model Configurations

Hyperparameters from `configs/models.yaml`.


---

# Appendix C — Vulnerability Inventory

20 planted demo vulnerabilities + 12 control scenarios in `results/demo_study/dataset.json`.


---

# Appendix D — Experiment Results

| Metric | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| TP | 14 | 15.2 | 15.8 | 16.2 |
| FP | 1 | 2.4 | 3.2 | 1.2 |
| FN | 6 | 4.8 | 4.2 | 3.8 |
| Precision | 0.9333 | 0.864 | 0.8329 | 0.9344 |
| Recall | 0.7 | 0.76 | 0.79 | 0.81 |
| F1 Score | 0.8 | 0.8074 | 0.8094 | 0.8661 |
| Accuracy | 0.7812 | 0.775 | 0.7687 | 0.8438 |


---

# Appendix E — Execution Timings

| Assessment phase | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| Shared evidence acquisition (s) | 380.0 | 12.5 | 12.5 | 12.5 |
| Model training (s) | 0.0 | 0.3531 | 3.391 | 0.0 |
| Inference / analysis (s) | 1590.0 | 0.1276 | 0.299 | 25.5986 |
| Human verification / reporting (s) | 170.0 | 936.96 | 1148.16 | 811.0 |
| Total workflow duration (s) | 2140.0 | 949.94 | 1164.35 | 849.1 |
| Time saving vs Human (%) | 0.0% | 55.61% | 45.59% | 60.32% |


---

# Appendix F — Test Results

`65/65` automated tests passing (`pytest -v`).


---

# Appendix G — Reproducibility

Commands in `docs/EXPERIMENT_EXECUTION_GUIDE.md`.


---

# Appendix H — Ethical Declaration

Loopback-only testing on BlogHub; zero fabricated empirical results.

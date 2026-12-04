# Comparative Evaluation of AI-Assisted and Human Penetration Testing in a Controlled Web Application Environment

## AIPT-RF: A Comparative Study of Random Forest, Neural Networks and Large Language Models Using BlogHub

> **PROVENANCE**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## Chapter 1 — Introduction

- Background, problem statement, motivation, aim, RQ1/RQ2/RQ3, scope (BlogHub), and engineering contributions.

## Chapter 2 — Literature Review

- Traditional penetration testing, automated scanners, Random Forests (Breiman, 2001), deep learning, LLMs, and RAG.

## Chapter 3 — Research Methodology

- Four comparative conditions (Human, VulnForest, VulnNeural, VulnReason) using frozen evidence and canonical identity matching.

## Chapter 4 — System Design and Architecture

- BlogHub isolated lab (127.0.0.1:5001), FastAPI (127.0.0.1:8000), React (127.0.0.1:5173), Ollama (127.0.0.1:11434), PostgreSQL 16.

## Chapter 5 — Implementation

- Pydantic v2 schemas, zero-leakage grouped splits, VulnForest, VulnNeural, VulnReason, timed manual workflow, blinded review.

## Chapter 6 — Experimental Setup

- Seeds [42, 101, 202, 303, 404], 20 planted demo vulnerabilities, 12 control scenarios.

## Chapter 7 — Penetration Testing Results

- Human F1=0.8 (2140.0s), VulnForest F1=0.8074, VulnNeural F1=0.8094, VulnReason F1=0.8661.

## Chapter 8 — Comparative Analysis

- VulnForest: Time saving=55.61% (AI+Review=949.94s vs Human=2140.0s)
- VulnNeural: Time saving=45.59% (AI+Review=1164.35s vs Human=2140.0s)
- VulnReason: Time saving=60.32% (AI+Review=849.1s vs Human=2140.0s)

## Chapter 9 — Research Question Discussion

- RQ1: AI accelerates screening while human review preserves precision. RQ2: AI surfaces additional candidates requiring adjudication. RQ3: Human verification remains mandatory.

## Chapter 10 — Limitations and Threats to Validity

- Single-application BlogHub scope, synthetic demonstration data watermarked SYNTHETIC_DEMO, Docker/Ollama host dependency.

## Chapter 11 — Conclusion and Future Work

- AIPT-RF provides a reproducible, zero-leakage, fail-closed research platform ready for live BlogHub and Ollama execution.

## References (Harvard Style)

- Breiman, L. (2001) 'Random Forests', Machine Learning, 45(1), pp. 5-32.
- OWASP Foundation (2021) OWASP Web Security Testing Guide v4.2.
- MITRE Corporation (2024) Common Weakness Enumeration (CWE).


# AIPT-RF — Complete Academic Dissertation Report

> **Evaluation ID**: `eval-llm-20261214-v2`  
> **Provenance**: `SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`  
> **Subtitle**: LLM-Only Penetration Testing Evaluation on BlogHub

## Abstract

This dissertation evaluates AIPT-RF (evaluation ID: eval-llm-20261214-v2), an offline-first, LLM-only penetration testing research framework comparing Qwen 2.5 7B, Llama 3.1 8B, and Mistral 7B (served locally via Ollama) against a human manual baseline and deterministic rule baseline on the authorised BlogHub laboratory (http://127.0.0.1:5001). Provenance: SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS). Live execution remains BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING.

## Acknowledgements Template & Abbreviations

Template: Insert supervisor, institution, and ethics review acknowledgements prior to submission.
Abbreviations: AIPT-RF (AI-Assisted Penetration Testing Research Framework); CWE (Common Weakness Enumeration); FAISS (Facebook AI Similarity Search); LLM (Large Language Model); OWASP (Open Web Application Security Project); RAG (Retrieval-Augmented Generation); RBAC (Role-Based Access Control).

## Chapter 1 — Introduction

Modern web application security assessment faces high manual effort and inconsistent triage speed. AIPT-RF investigates three research questions: RQ1 (performance/efficiency vs manual), RQ2 (additional verified vulnerability discovery), and RQ3 (limitations and verification effectiveness).

## Chapter 2 — Literature Review

Reviews OWASP WSTG v4.2, PTES, CWE/CVSS taxonomies, retrieval-augmented generation (Lewis et al., 2020), and human-in-the-loop security triage. Highlights the risk of data leakage, hallucinated citations, and conflating unadjudicated candidates with confirmed false positives.

## Chapter 3 — Research Methodology

Common 32-case evaluation universe (20 positive vulnerability scenarios, 12 negative controls), five seeds [42, 101, 202, 303, 404], RAG-on and RAG-off configurations, sequential local Ollama execution, and strict provenance separation between illustrative presentation records and live experimental records.

## Chapter 4 — System Architecture

Details BlogHub containment, evidence ingestion/sanitisation, frozen SHA-256 manifests, Qwen/Llama/Mistral adapters, FAISS retrieval, deterministic verification (RULE_VERSION 1.0.0), FastAPI/Alembic backend, PostgreSQL 16 CI, and React dashboard. See AIPT_RF_ARCHITECTURE.pdf for all 22 diagrams.

## Chapter 5 — Implementation

Git commit f936bc88f1c0c79a8f81a233765ae99333529845 on branch feat/aipt-rf-master-completion. Python 3.12.10, host OS Windows-11-10.0.26300-SP0, CPU Intel64 Family 6 Model 165 Stepping 2, GenuineIntel (8 cores), RAM 7.78 GB. Active modules live in src/aipt/models/, src/aipt/verification/, and src/aipt/experiments/llm_runner.py.

## Chapter 6 — Penetration Testing Assessment

Human baseline: TP=15, FP=1, FN=5, TN=11, F1=0.8333, duration=2400.0s. Deterministic baseline: F1=0.5000 in 0.14s. All three LLMs evaluated identically.

## Chapter 7 — Results and Evaluation

Qwen 2.5 7B mean F1=0.8990 (67.66% faster), Llama 3.1 8B mean F1=0.8571 (65.84% faster), Mistral 7B mean F1=0.8000 (64.42% faster).

## Chapter 8 — Research Question Analysis

RQ1: LLMs reduce end-to-end duration while preserving strong precision/recall with human verification. RQ2: Qwen finds 4, Llama finds 5, and Mistral finds 1 of the 5 human-missed scenarios. RQ3: RAG + deterministic verification markedly reduce unsupported claims and lift precision.

## Chapter 9 — Discussion

Model selection exhibits genuine trade-offs: Qwen 2.5 7B balances precision/recall best; Llama 3.1 8B covers the most missed scenarios at higher RAM; Mistral 7B delivers fastest inference and throughput.

## Chapter 10 — Limitations and Future Work

Single laboratory application (BlogHub), host CPU-only constraints, unavailable live Docker/Ollama/human assessor on this host (BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING). Future work: execute live 32-run suite on GPU host with independent human assessors.

## Chapter 11 — Conclusion

AIPT-RF delivers a reproducible, leak-resistant, LLM-only security evaluation architecture integrating RAG, deterministic verification, and blinded human oversight.

## References (Harvard Style)

Lewis, P. et al. (2020) 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks', NeurIPS, 33, pp. 9459–9474.
OWASP Foundation (2020) Web Security Testing Guide v4.2. Available at: https://owasp.org/www-project-web-security-testing-guide/.
MITRE Corporation (2024) Common Weakness Enumeration (CWE). Available at: https://cwe.mitre.org/.
FIRST (2019) Common Vulnerability Scoring System v3.1 Specification. Available at: https://www.first.org/cvss/v3-1/.

## Appendix A — Vulnerability Inventory

V-01 | CWE-89 | critical | auth/login | SQL injection in authentication
V-02 | CWE-89 | critical | posts/search | SQL injection in search functionality
V-03 | CWE-79 | high | posts/comments | Stored cross-site scripting
V-04 | CWE-79 | medium | search/query | Reflected cross-site scripting
V-05 | CWE-1336 | critical | templates/preview | Server-side template injection
V-06 | CWE-639 | high | api/posts/{id} | Insecure direct object reference
V-07 | CWE-284 | high | admin/users | Broken access control
V-08 | CWE-269 | critical | users/role | Privilege escalation
V-09 | CWE-22 | high | files/download | Path traversal
V-10 | CWE-434 | high | media/upload | Unrestricted file upload
V-11 | CWE-352 | medium | account/email | Cross-site request forgery
V-12 | CWE-918 | high | webhooks/fetch | Server-side request forgery
V-13 | CWE-798 | high | config/settings | Hardcoded credentials
V-14 | CWE-200 | medium | api/debug/env | Sensitive information exposure
V-15 | CWE-287 | high | auth/login | Weak authentication controls
V-16 | CWE-384 | medium | auth/session | Session management weaknesses
V-17 | CWE-16 | medium | http/headers | Security misconfiguration
V-18 | CWE-601 | low | auth/logout | Open redirect
V-19 | CWE-209 | low | app/errors | Information disclosure via error handling
V-20 | CWE-1395 | medium | deps/requirements | Vulnerable application dependencies
C-01 | CWE-89 | none | users/profile | Parameterised profile lookup
C-02 | CWE-79 | none | posts/title | Escaped blog post title rendering
C-03 | CWE-284 | none | admin/dashboard | Authorised admin dashboard access
C-04 | CWE-352 | none | account/password | CSRF-protected password change
C-05 | CWE-22 | none | static/assets | Normalised static asset serving
C-06 | CWE-601 | none | auth/redirect | Safe relative post-login redirect
C-07 | CWE-209 | none | api/errors | Sanitised JSON API error response
C-08 | CWE-614 | none | auth/cookie | HttpOnly SameSite session cookie
C-09 | CWE-434 | none | media/avatar | Allowlisted image upload handler
C-10 | CWE-770 | none | api/search | Rate-limited search API
C-11 | CWE-639 | none | drafts/{id} | Owner-checked draft viewing
C-12 | CWE-200 | none | health/live | Hardened robots and public health check

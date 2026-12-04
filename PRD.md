# Product Requirements Document (PRD)

## Table of Contents

- [1. Product Vision & Problem Statement](#1-product-vision-&-problem-statement)
- [2. Research Objectives & User Roles](#2-research-objectives-&-user-roles)
- [3. Functional & Non-Functional Requirements](#3-functional-&-non-functional-requirements)
- [4. Acceptance Criteria & Constraints](#4-acceptance-criteria-&-constraints)

## 1. Product Vision & Problem Statement

Deliver a reproducible, leakage-free research platform comparing manual penetration testing against three local AI paradigms on a single controlled vulnerable web application (BlogHub).

## 2. Research Objectives & User Roles

Roles enforced by `backend/auth.py`: `analyst` (evidence import & model runs), `reviewer` (blinded finding verification), `evaluator` (ground-truth vault & final evaluation).

## 3. Functional & Non-Functional Requirements

- 4 execution modes (`synthetic_smoke`, `synthetic_demo`, `real_bloghub`, `final_comparison`).
- Fail-closed runtime containment gate (`runtime_containment_verified == true`).
- Strict `SYNTHETIC_DEMO` vs `REAL_BLOGHUB_EXPERIMENT` separation.

## 4. Acceptance Criteria & Constraints

All automated unit, integration, security, leakage, and deliverable validation tests must pass; simulated results must never masquerade as empirical BlogHub evidence.

## Related Documentation

- `ARCHITECTURE.md`
- `SECURITY.md`

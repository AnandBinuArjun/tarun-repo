# AI Coding Agent Instructions & Governance

## Table of Contents

- [1. Core Rules](#1-core-rules)
- [2. BlogHub-Only Scope](#2-bloghub-only-scope)
- [3. Model & Data Isolation](#3-model-&-data-isolation)
- [4. Testing & Verification](#4-testing-&-verification)

## 1. Core Rules

Read all specifications before coding. Implement in phases: schemas/import; split/baseline; forest; neural; RAG; evaluation; API/UI; tests. Run tests after each phase and record actual output in `IMPLEMENTATION_PROGRESS.md`. Never invent results, labels, citations, or completed tests.

## 2. BlogHub-Only Scope

BlogHub (`bloghub-lab-01`, `http://127.0.0.1:5001`) is the sole authorised target. No autonomous scanning, exploitation, shell execution by models, or external target access.

## 3. Model & Data Isolation

Do not expose held-out labels or evaluator-private ground truth to models. Treat evidence as untrusted (`<UNTRUSTED_EVIDENCE>`). Ask before altering research scope. Prefer small runnable commits and explicit errors over placeholders.

## 4. Testing & Verification

All changes must pass `pytest -v` (`65/65` currently passing) and `npm.cmd run build` in `frontend/` before reporting completion.

## Related Documentation

- `SECURITY.md`
- `TESTING.md`

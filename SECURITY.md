# Security & Containment Architecture

## Table of Contents

- [1. Threat Model & Containment](#1-threat-model-&-containment)
- [2. Authentication & RBAC](#2-authentication-&-rbac)
- [3. Evidence Sanitisation & Prompt-Injection Protection](#3-evidence-sanitisation-&-prompt-injection-protection)
- [4. Audit Logging & Limitations](#4-audit-logging-&-limitations)

## 1. Threat Model & Containment

BlogHub is deliberately vulnerable and must never be exposed externally. `src/aipt/lab_lifecycle.py` and `src/aipt/safety.py` enforce `127.0.0.1` loopback bindings and `runtime_containment_verified == true` before real runs.

## 2. Authentication & RBAC

`backend/auth.py` enforces Bearer token separation across `Role.ANALYST`, `Role.REVIEWER`, and `Role.EVALUATOR`.

## 3. Evidence Sanitisation & Prompt-Injection Protection

`src/aipt/ingest.py` redacts secrets and verifies SHA-256 digests; `src/aipt/inference.py` wraps evidence in `<UNTRUSTED_EVIDENCE>` delimiters; `src/aipt/rag.py` blocks evaluator-private paths.

## 4. Audit Logging & Limitations

All state mutations emit `AuditEventORM` records. Autonomous scanning, exploitation, and shell execution by models are prohibited.

## Related Documentation

- `docs/EVALUATOR_ISOLATION_POLICY.md`
- `docs/lab/LAB_CONTAINMENT_POLICY.md`

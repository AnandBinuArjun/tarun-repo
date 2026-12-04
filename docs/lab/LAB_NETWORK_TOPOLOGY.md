# Laboratory Network Topology

## Table of Contents

- [1. Purpose & Scope](#1-purpose-&-scope)
- [2. Technical Details](#2-technical-details)
- [3. Operational Controls](#3-operational-controls)

## 1. Purpose & Scope

Loopback-only host ports (`5001`, `8000`, `5173`, `11434`) and internal Docker networking for MailHog, PHPMailer, and internal HTTP.

## 2. Technical Details

Implemented in `src/aipt/lab_lifecycle.py`, `src/aipt/safety.py`, `backend/routes/lab.py`, and `configs/bloghub.yaml`.

## 3. Operational Controls

All live container experiments fail closed unless `runtime_containment_verified == true`.

## Related Documentation

- `SECURITY.md`
- `configs/bloghub.yaml`

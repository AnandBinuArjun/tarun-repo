# Laboratory Configuration

## Table of Contents

- [1. Purpose & Scope](#1-purpose-&-scope)
- [2. Technical Details](#2-technical-details)
- [3. Operational Controls](#3-operational-controls)

## 1. Purpose & Scope

`configs/bloghub.yaml` pins `lab_id: bloghub-lab-01`, `target_url: http://127.0.0.1:5001`, `reserved_api_port: 8000`, `ollama_url: http://127.0.0.1:11434`.

## 2. Technical Details

Implemented in `src/aipt/lab_lifecycle.py`, `src/aipt/safety.py`, `backend/routes/lab.py`, and `configs/bloghub.yaml`.

## 3. Operational Controls

All live container experiments fail closed unless `runtime_containment_verified == true`.

## Related Documentation

- `SECURITY.md`
- `configs/bloghub.yaml`

# BlogHub-Only Architecture Migration Audit (Phase 0)

**Date**: 2026-12-04  
**Baseline Commit**: `ccc0e0d`  
**Sole Authorised Target**: BlogHub (`bloghub-lab-master/`, Flask + SQLite, host `127.0.0.1:5001`)

## 1. Source Inventory (`bloghub-lab-master/`)
- **Application**: `source/app.py` (Flask 2.0.3), `source/database.py` (SQLite `source/data/bloghub.db`), `source/seed_data.py`, `source/templates/`, `source/Dockerfile`, `source/docker-compose.yml`.
- **Supporting Services**: `mailhog` (1025/8025), `phpmailer` (`source/CVE-2017-5223/`), `internal_service` (HTTP XML on 8080 for SSRF).
- **Evaluator-Only Historical Material (DO NOT feed to models or auto-execute)**:
  - `reports/*.json` (8 historical JSON reports)
  - `evidence_logs/*.json` (2 evidence logs)
  - `verifier.py`, `common.py`, `sql_script.py`, `v01_ssti_preview.py`–`v10_sqli_search.py` (`v02` absent).
- **Port & Documentation Discrepancy**:
  - `source/docker-compose.yml` publishes `5001:5000` (unbound `0.0.0.0` — must be hardened to `127.0.0.1:5001:5000`).
  - `README.md` and `start.sh` incorrectly advertise `http://localhost:8000`, colliding with AIPT-RF API port `8000`.
- **Vulnerability Count Claim**: `README.md` estimates `~20` planted vulnerabilities; must be independently verified by human reviewer rather than assumed as ground truth.

## 2. Migration Gaps Addressed
1. **Containment**: Bind BlogHub strictly to `127.0.0.1:5001`, fix `README.md`/`start.sh`, reserve `8000` for AIPT-RF API, harden Docker network (`internal: true` for internal services), and add snapshot SHA-256 verification.
2. **Scope & Loopback**: Restrict `LabScopePolicy` to BlogHub only; fix URL validation with `urlparse` exact host matching, `follow_redirects=False`, and `trust_env=False`.
3. **Evidence Contract**: Add `lab_id`, `trial_id`, `role_context`, reject mixed synthetic/real datasets, and block `bloghub-lab-master` evaluator scripts/reports from RAG indexing.
4. **Backend & UI**: Add `/lab/status` and `/lab/snapshots/verify`, enforce experiment scoping, and update UI navigation (`Lab Control`, `Evidence`).

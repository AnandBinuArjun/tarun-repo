# BlogHub Scope Validation (Task 02)

- **Status**: `VERIFIED`
- **Authorised Laboratory ID**: `bloghub-lab-01`
- **Authorised BlogHub URL**: `http://127.0.0.1:5001`
- **Reserved Research API Port**: `8000`
- **Local Ollama Endpoint**: `http://127.0.0.1:11434`

## Codebase Audit Findings
1. Searched `configs/`, `src/`, `backend/`, `frontend/src/`, and `tests/` for stale non-BlogHub targets (`dvwa`, `metasploitable`, `juice_shop`, `webgoat`).
2. **Zero** active non-BlogHub target configurations exist in `configs/`, `src/`, `backend/`, or `frontend/src/`.
3. `src/aipt/safety.py` (`LabScopePolicy.check_target_alias` & `check_url`) enforces `bloghub-lab-01` and loopback-only URLs (`127.0.0.1:5001`, `127.0.0.1:11434`), rejecting arbitrary external URLs and non-BlogHub target aliases (`tests/unit/test_bloghub_migration.py::test_bloghub_only_scope_and_loopback_url_validation`).

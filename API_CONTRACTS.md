# API contracts (BlogHub-Only)
Local FastAPI JSON API on `127.0.0.1:8000`; UUID IDs, UTC timestamps, versioned schemas.
- `GET /health` & `GET /health/dependencies` (DB, disk, Ollama, model artifacts)
- `GET /lab/status` & `POST /lab/snapshots/verify` (BlogHub `127.0.0.1:5001` containment & `bloghub.db` SHA-256 verification)
- `POST /observations/import` (bounded batch, rejects mixed synthetic/real batches) & `GET /observations`
- `POST /experiments` & `GET /experiments`
- `POST /models` & `GET /models`
- `POST /runs` (unified runner: `rule_baseline`, `vuln_forest`, `vuln_neural`, `vuln_reason`), `POST /runs/{id}/cancel`, `GET /runs/{id}`, `GET /runs/{id}/findings`
- `POST /findings/{id}/reviews` & `GET /findings/{id}/reviews`
- `GET /experiments/{id}/metrics` & `GET /experiments/{id}/export`
- `POST /ground-truth` & `GET /ground-truth` (restricted to `reviewer`/`evaluator` roles; `403` for `analyst`)
Errors: 400 malformed, 403 forbidden, 404 missing, 409 conflict, 422 invalid schema, 503 auth unconfigured. No arbitrary URLs or executable commands.

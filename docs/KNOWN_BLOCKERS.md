# Known Blockers

1. **Docker Unavailable (`BLOCKED`)**: `docker` CLI is not installed on this Windows host; live BlogHub container startup and runtime network inspection cannot execute here.
2. **Ollama Unavailable (`BLOCKED`)**: `ollama` is not installed or running on `127.0.0.1:11434`; live `VulnReason` (`qwen2.5:7b-instruct`) inference is blocked.
3. **PostgreSQL 16 Server Unavailable (`BLOCKED`)**: `psql` / PostgreSQL server is not running on this host; Alembic migrations are verified on SQLite locally and configured for PostgreSQL in CI/Docker.
4. **Human Assessor & Reviewers (`HUMAN_ACTION_REQUIRED`)**: Locked manual pentest baseline (`aipt manual-import`) and blinded human verification (`POST /findings/{id}/reviews`) require human operator execution.

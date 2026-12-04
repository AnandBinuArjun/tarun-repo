# Controlled Virtual Laboratory (BlogHub-Only)
Run BlogHub (`bloghub-lab-master/source/`) inside a disposable dedicated VM or isolated Docker environment with default-deny egress and no external connectivity during trials.
- Bind BlogHub strictly to `127.0.0.1:5001` (container port `5000`); reserve `127.0.0.1:8000` for the AIPT-RF FastAPI backend.
- Keep `mailhog`, `phpmailer`, and `internal_service` on an internal-only Docker network (`internal: true`) with no host port exposure.
- Do not mount Docker socket, host credentials, or the AIPT-RF research database into target containers.
- Snapshot the seeded SQLite database (`bloghub.db`) with the application stopped, record its SHA-256 hash and container image digests, and restore before each independent trial.
- Fail closed if containment or snapshot verification fails.

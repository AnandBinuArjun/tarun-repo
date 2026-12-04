# Live Lab Execution Report (Task 07)

- **Status**: `BLOCKED` (`docker` CLI and Docker Compose are not installed on this Windows host).
- **Operator Installation Instructions (Windows 11)**:
  1. Enable WSL2 (`wsl --install`) and install **Docker Desktop for Windows** with operator approval.
  2. Start Docker Desktop, build/start BlogHub from `bloghub-lab-master/source/docker-compose.yml`, and verify `http://127.0.0.1:5001/health`.
  3. Snapshot `bloghub.db` with the application stopped and record its SHA-256 before running `mode="real_bloghub"`.

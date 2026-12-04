# Preflight Validation Report

- **Timestamp (UTC)**: 2026-12-04T22:14:20.146649+00:00
- **OS / Python**: Windows-11-10.0.26300-SP0 / Python 3.12.10
- **CPU / CUDA / Disk Free**: 8 cores / CUDA=False / 17.36 GB
- **PyTorch / scikit-learn / pandas**: 2.15.0+cpu / 1.9.1 / 3.1.1
- **Docker CLI**: `False`
- **PostgreSQL CLI**: `False`
- **Ollama CLI / Daemon**: `False` / `False`
- **BlogHub Containment Config**: `True` (`http://127.0.0.1:5001`)

## Blockers
- Docker CLI unavailable: live BlogHub container execution blocked.
- Ollama daemon unreachable on 127.0.0.1:11434: live VulnReason LLM inference blocked.
- PostgreSQL CLI unavailable: using SQLite fallback locally.

# Operator Experiment Checklist (Real Study)

1. [ ] Install Git for Windows and create feature branch / PR to `https://github.com/AnandBinuArjun/tarun-repo`.
2. [ ] Provision PostgreSQL 16 (`docker compose up -d postgres`), set `SYNC_DATABASE_URL`, and run `alembic upgrade head`.
3. [ ] Install Ollama locally (`ollama pull qwen2.5:7b-instruct` and `nomic-embed-text`) and start `ollama serve` on `127.0.0.1:11434`.
4. [ ] Provision isolated host-only VMs (`192.168.56.0/24` with no NAT/bridged/gateway) for DVWA, OWASP Juice Shop, WebGoat, and optional Metasploitable 2; record snapshot hashes.
5. [ ] Export sanitised observations (`is_synthetic=false`) and import via `aipt import`.
6. [ ] Conduct timed manual pentest trials and ingest locked submissions via `aipt manual-import`.
7. [ ] Train `VulnForest` and `VulnNeural` across preregistered seeds (`42, 101, 202, 303, 404`), run `VulnReason` (with and without RAG ablation), and submit blinded human reviews.
8. [ ] Export final tables via `scripts/export_results.py` and populate `docs/DISSERTATION_RESULT_TEMPLATE.md`.

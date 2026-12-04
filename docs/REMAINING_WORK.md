# Remaining Work (Hardware / Operator Dependent)

1. **Docker Desktop / Compose (`BLOCKED`)**: Install Docker on the host, start the isolated BlogHub container (`127.0.0.1:5001`), verify `runtime_containment_verified == true`, and collect genuine BlogHub observations.
2. **Ollama (`BLOCKED`)**: Install Ollama (`127.0.0.1:11434`), pull `qwen2.5:7b-instruct`, and execute the 5 seeded `VulnReason` runs (`42, 101, 202, 303, 404`).
3. **Human Manual Baseline & Blinded Adjudication (`HUMAN_ACTION_REQUIRED`)**: Conduct real timed manual assessment via `/manual/sessions` and blinded human verification via `/findings/{id}/reviews`, then run `--mode final_comparison`.

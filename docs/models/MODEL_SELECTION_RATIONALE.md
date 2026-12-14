# Model Selection Rationale

## 1. Current Three-LLM Selection
Following the LLM-only migration (`070e772`), AIPT-RF compares three independent 7B–8B local instruction-tuned LLMs running via Ollama (`http://127.0.0.1:11434`) to evaluate accuracy, RAG lift, verification overhead, and resource efficiency on identical frozen **BlogHub** evidence:

- **Qwen 2.5 7B** (`qwen2.5:7b`) — strong structured JSON adherence and reasoning density.
- **Llama 3.1 8B** (`llama3.1:8b`) — widely adopted open-weights baseline for security reasoning.
- **Mistral 7B** (`mistral:7b`) — fast inference footprint for resource-constrained local hosts.

Legacy classical ML/MLP models (`VulnForest`, `VulnNeural`) were archived under `archive/legacy_ml_20261214/` so the primary comparative study focuses squarely on **RQ1–RQ3** for local LLM-assisted assessment versus human manual testing and a deterministic rule baseline.

## 2. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../../configs/models.yaml](../../configs/models.yaml)

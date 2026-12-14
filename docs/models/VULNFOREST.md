# VulnForest — Archived Legacy Model

> **Status**: **ARCHIVED (`070e772`)** — Legacy Random Forest implementation (`train_forest.py`, `test_forest.py`) was moved to `archive/legacy_ml_20261214/` during the AIPT-RF **LLM-Only Architecture Migration**.

## 1. Current Active Suite
AIPT-RF now evaluates exclusively three local Ollama LLMs against the authorised **BlogHub** laboratory (`bloghub-lab-01`, `http://127.0.0.1:5001`), alongside the **Deterministic Verification Engine**, **Deterministic Rule Baseline**, and **Human Manual Baseline**:

- **Qwen 2.5 7B** (`vulnreason_qwen` / `qwen2.5:7b`)
- **Llama 3.1 8B** (`vulnreason_llama` / `llama3.1:8b`)
- **Mistral 7B** (`vulnreason_mistral` / `mistral:7b`)

## 2. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../../configs/models.yaml](../../configs/models.yaml)

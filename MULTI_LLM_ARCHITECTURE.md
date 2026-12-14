# Multi-LLM Architecture (LLM-Only Migration)

AIPT-RF uses three independent local LLMs served by Ollama (`http://127.0.0.1:11434`):

| Model ID | Display Name | Ollama Model Tag | Adapter Module |
| :--- | :--- | :--- | :--- |
| `vulnreason_qwen` | Qwen 2.5 7B | `qwen2.5:7b` | `src/aipt/models/qwen.py` |
| `vulnreason_llama` | Llama 3.1 8B | `llama3.1:8b` | `src/aipt/models/llama.py` |
| `vulnreason_mistral` | Mistral 7B | `mistral:7b` | `src/aipt/models/mistral.py` |

Legacy `VulnForest` and `VulnNeural` training files are archived under `archive/legacy_ml_20261214/` and removed from `MODEL_REGISTRY` (`src/aipt/models/registry.py`).

## Shared Components
- **Ollama Provider**: `src/aipt/models/ollama_provider.py` (loopback-only, timeouts, retries, error taxonomy, sequential load/unload).
- **Central Config**: `configs/models.yaml`, `configs/rag.yaml`, `configs/verification.yaml`.
- **Shared RAG**: `src/aipt/rag.py` (FAISS `IndexFlatIP` + NumPy fallback, untrusted delimiters, forbidden evaluator patterns).
- **Post-Inference Verification**: `src/aipt/verification/engine.py` (`SUPPORTED`, `INCONCLUSIVE`, `REJECTED`).
- **32-Run Experiment Runner**: `src/aipt/experiments/llm_runner.py` (3 LLMs × 5 seeds × RAG on/off + 1 `DeterministicRuleBaseline` + 1 manual baseline slot).

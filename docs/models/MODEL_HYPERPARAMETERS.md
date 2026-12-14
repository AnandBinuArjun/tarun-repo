# Model Hyperparameters & Configuration

## 1. Centralised Configuration (`configs/models.yaml`)
All inference parameters are pinned centrally in `configs/models.yaml`, `configs/rag.yaml`, and `configs/verification.yaml`:

- **Ollama Endpoint**: `http://127.0.0.1:11434` (`execution_mode: sequential`, `timeout_seconds: 300`)
- **Models**: `qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`
- **Inference Settings**: `temperature: 0.0`, `context_length: 4096`, `max_output_tokens: 1024`, `top_p: 0.9`
- **Experiment Seeds**: `[42, 101, 202, 303, 404]` (`repetitions: 5`, RAG ablation enabled)
- **Deterministic Verification**: `RULE_VERSION = "1.0.0"` (`configs/verification.yaml`)

Effective runtime settings and model digests are logged per run when Ollama is available. Temperature `0.0` alone is not claimed to guarantee byte-identical LLM outputs across hardware/runtime builds.

## 2. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [../../configs/models.yaml](../../configs/models.yaml)
- [../../tests/unit/test_llm_only_architecture.py](../../tests/unit/test_llm_only_architecture.py)

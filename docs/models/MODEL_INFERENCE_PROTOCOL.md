# Model Inference Protocol

## 1. Shared Evidence-to-Finding Pipeline
Each active LLM (**Qwen 2.5 7B**, **Llama 3.1 8B**, **Mistral 7B**) executes sequentially through `src/aipt/models/ollama_provider.py` and `src/aipt/experiments/llm_runner.py` (32 planned runs: 3 LLMs × 5 seeds × RAG on/off + 1 deterministic baseline + 1 manual baseline slot):

1. Consumes equivalent frozen, sanitised, SHA-256-verified **BlogHub** `Observation` records.
2. Wraps untrusted evidence and defensive RAG references (`configs/rag.yaml`) in explicit delimiters.
3. Validates structured JSON responses (`src/aipt/models/base.py`) and blocks external Ollama URLs.
4. Passes candidate findings through the **Deterministic Verification Engine** (`RULE_VERSION = "1.0.0"`) classifying outcomes as `SUPPORTED`, `INCONCLUSIVE`, or `REJECTED`.
5. Routes surviving candidates to blinded independent human adjudication.

## 2. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../../DETERMINISTIC_VERIFICATION.md](../../DETERMINISTIC_VERIFICATION.md)

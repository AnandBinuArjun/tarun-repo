# Model Limitations

## 1. Methodological & Technical Limitations
- **Evidence Analysis vs Live Exploitation**: The LLMs evaluate frozen, sanitised BlogHub observations and never execute autonomous exploitation, shell commands, or external network requests.
- **Hallucination & Citation Risk**: Without shared defensive RAG and post-inference deterministic verification (`RULE_VERSION = "1.0.0"`), LLMs can emit unsupported claims or lower-precision candidates.
- **Presentation Evaluation Ablation Gap** (`SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE`): Turning RAG off reduces F1 across all three models — Qwen 2.5 7B (`0.8987 → 0.7743`), Llama 3.1 8B (`0.8570 → 0.7436`), and Mistral 7B (`0.8000 → 0.6980`).
- **Host Resource Requirements**: Local 7B–8B inference consumes ~4.9–5.8 GB RAM in the presentation scenario (`qwen`: `5179.24 MB`, `llama`: `5783.18 MB`, `mistral`: `4927.16 MB`).
- **Live Execution Blockers**: Live Ollama (`qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`), Docker, and human assessor runs remain `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING`.

## 2. Related Documentation
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../FINAL_COMPLETION_REPORT.md](../FINAL_COMPLETION_REPORT.md)

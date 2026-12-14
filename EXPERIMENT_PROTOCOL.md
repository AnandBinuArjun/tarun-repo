# LLM-Only Experiment Protocol

## 32 Planned Runs (`src/aipt/experiments/llm_runner.py`)
1. **Primary Evaluation (15 runs)**: `vulnreason_qwen`, `vulnreason_llama`, `vulnreason_mistral` × seeds `[42, 101, 202, 303, 404]` with `rag_enabled=True`.
2. **RAG Ablation (15 runs)**: 3 LLMs × 5 seeds with `rag_enabled=False`.
3. **Deterministic Baseline (1 run)**: `DeterministicRuleBaseline` (non-AI control).
4. **Human Manual Baseline (1 assessment)**: timed, locked session via `backend/routes/manual.py`.

Execution order is counterbalanced per seed; models are unloaded sequentially after each seed block. Unavailable Ollama runtimes are preserved as `blocked_ollama_unavailable` without fabrication.

# LLM-Only Architecture Overview

## 1. Purpose
Following commit `070e772`, AIPT-RF operates exclusively as a local LLM-assisted vulnerability assessment framework against the authorised **BlogHub** laboratory (`bloghub-lab-01`, `http://127.0.0.1:5001`). Legacy classical ML and MLP models (`VulnForest`, `VulnNeural`) are archived under `archive/legacy_ml_20261214/` and are no longer part of active evaluation pipelines.

## 2. Active Components
| Component | Implementation | Configuration / Notes |
| :--- | :--- | :--- |
| **Qwen 2.5 7B** | `src/aipt/models/qwen.py` | `vulnreason_qwen` / `qwen2.5:7b` via local Ollama (`127.0.0.1:11434`) |
| **Llama 3.1 8B** | `src/aipt/models/llama.py` | `vulnreason_llama` / `llama3.1:8b` via local Ollama (`127.0.0.1:11434`) |
| **Mistral 7B** | `src/aipt/models/mistral.py` | `vulnreason_mistral` / `mistral:7b` via local Ollama (`127.0.0.1:11434`) |
| **Shared Ollama Provider & Registry** | `src/aipt/models/ollama_provider.py`, `src/aipt/models/registry.py` | Rejects external URLs; sequential execution |
| **Deterministic Verification Engine** | `src/aipt/verification/rules.py`, `src/aipt/verification/engine.py` | `RULE_VERSION = "1.0.0"`; classifies findings as `SUPPORTED`, `INCONCLUSIVE`, or `REJECTED` |
| **Experiment Orchestrator** | `src/aipt/experiments/llm_runner.py` | 32 planned runs: 3 LLMs × 5 seeds (`42, 101, 202, 303, 404`) × RAG on/off + 1 deterministic baseline + 1 manual baseline slot |
| **Baselines** | Deterministic rule baseline + Human manual assessment baseline | Locked manual baseline precedes AI comparison |

## 3. Configuration Files
- `configs/models.yaml`
- `configs/rag.yaml`
- `configs/verification.yaml`

## 4. Presentation & Live Status
- **Presentation Evaluation (`SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)`)**: stored in `results/presentation_evaluation/` with generated reports, 20 diagrams, 35 charts, and executive deliverables in `deliverables/`.
- **Live Laboratory Evaluation (`LIVE_LABORATORY_EVALUATION`)**: `results/live_experiments/LIVE_STATUS.json` records `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING` until Docker, local Ollama (`qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`), and human assessor inputs are available on the execution host.

## 5. Related Documentation
- [MODEL_COMPARISON.md](MODEL_COMPARISON.md)
- [../../MULTI_LLM_ARCHITECTURE.md](../../MULTI_LLM_ARCHITECTURE.md)
- [../../DETERMINISTIC_VERIFICATION.md](../../DETERMINISTIC_VERIFICATION.md)
- [../../EXPERIMENT_PROTOCOL.md](../../EXPERIMENT_PROTOCOL.md)

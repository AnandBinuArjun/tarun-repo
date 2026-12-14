# Model Reproducibility

## 1. Reproducibility Controls
- Fixed experiment seeds `[42, 101, 202, 303, 404]` pinned in `configs/models.yaml`.
- Sequential local Ollama execution (`http://127.0.0.1:11434`) with effective runtime parameter and model digest logging.
- SHA-256 verification for frozen observations, RAG corpora, and generated evaluation manifests (`results/presentation_evaluation/manifest.json`).
- Strict separation between `SCENARIO_BASED_PRESENTATION` (`results/presentation_evaluation/`) and `LIVE_LABORATORY_EVALUATION` (`results/live_experiments/LIVE_STATUS.json`).
- Automated consistency checks in `tests/unit/test_llm_only_architecture.py` and `tests/research/test_llm_presentation_deliverables.py` (`8/8 passed`).

## 2. Related Documentation
- [LLM_ONLY_OVERVIEW.md](LLM_ONLY_OVERVIEW.md)
- [../FINAL_TEST_REPORT.md](../FINAL_TEST_REPORT.md)

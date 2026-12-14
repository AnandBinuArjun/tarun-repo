"""LLM-only experiment orchestration (32 planned runs: 3 LLMs x 5 seeds x RAG on/off + 2 baselines)."""

from aipt.experiments.llm_runner import DEFAULT_SEEDS, run_llm_only_experiment

__all__ = ["DEFAULT_SEEDS", "run_llm_only_experiment"]

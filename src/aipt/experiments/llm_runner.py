"""LLM-only multi-model experiment runner (Qwen 2.5 7B, Llama 3.1 8B, Mistral 7B)."""

from __future__ import annotations

import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from aipt.features import DeterministicRuleBaseline
from aipt.models.base import LLMFinding
from aipt.models.ollama_provider import OllamaProvider
from aipt.models.registry import MODEL_REGISTRY, get_model_adapter
from aipt.schemas import Observation
from aipt.verification.engine import DeterministicVerificationEngine

DEFAULT_SEEDS = [42, 101, 202, 303, 404]


def run_llm_only_experiment(
    observations: list[Observation],
    output_dir: Path,
    *,
    seeds: list[int] | None = None,
    rag_ablation: bool = True,
    ollama_base_url: str = "http://127.0.0.1:11434",
    provider: OllamaProvider | None = None,
    experiment_id: str | None = None,
) -> dict[str, Any]:
    """Execute the sequential LLM-only comparative protocol (never fabricates blocked runs).

    Planned runs with 5 seeds and RAG ablation:
      - 3 LLMs x 5 seeds x RAG-on (15)
      - 3 LLMs x 5 seeds x RAG-off (15)
      - 1 DeterministicRuleBaseline run
      - 1 Human manual baseline slot (status='pending_human_assessment')
      Total = 32 planned runs.
    """
    exp_id = experiment_id or f"llm-exp-{uuid4().hex[:12]}"
    run_seeds = list(seeds) if seeds is not None else list(DEFAULT_SEEDS)
    output_dir.mkdir(parents=True, exist_ok=True)
    shared_provider = provider or OllamaProvider(base_url=ollama_base_url)
    verifier = DeterministicVerificationEngine()

    model_ids = list(MODEL_REGISTRY.keys())
    rag_modes = [True, False] if rag_ablation else [True]
    llm_runs: list[dict[str, Any]] = []
    verification_summaries: list[dict[str, Any]] = []

    for seed in run_seeds:
        rng = random.Random(seed)
        ordered_models = list(model_ids)
        rng.shuffle(ordered_models)  # Counterbalance execution order per seed
        for model_id in ordered_models:
            adapter = get_model_adapter(model_id, provider=shared_provider)
            adapter.initialise()
            for rag_on in rag_modes:
                res = adapter.predict(observations, rag_enabled=rag_on, seed=seed)
                findings = [LLMFinding(**f) for f in res["findings"]]
                ver = verifier.verify_batch(findings, observations)
                verification_summaries.append(
                    {
                        "model_id": model_id,
                        "seed": seed,
                        "rag_enabled": rag_on,
                        "rule_version": ver["rule_version"],
                        "counts": ver["counts"],
                    }
                )
                llm_runs.append(
                    {
                        "experiment_id": exp_id,
                        "model_id": model_id,
                        "model_name": res["model_name"],
                        "seed": seed,
                        "rag_enabled": rag_on,
                        "status": res["status"],
                        "error": res["error"],
                        "inference_seconds": res["inference_seconds"],
                        "failure_duration_seconds": res["failure_duration_seconds"],
                        "raw_finding_count": len(res["findings"]),
                        "verification_counts": ver["counts"],
                        "error_taxonomy": res["error_taxonomy"],
                        "resources": res["resources"],
                    }
                )
            adapter.unload()

    # Non-AI Deterministic Rule Baseline
    t0 = time.perf_counter_ns()
    baseline = DeterministicRuleBaseline()
    baseline_findings = baseline.predict(observations, uuid4())
    baseline_s = round((time.perf_counter_ns() - t0) / 1e9, 6)
    deterministic_baseline_run = {
        "experiment_id": exp_id,
        "model_id": "deterministic_rule_baseline",
        "status": "completed",
        "finding_count": len(baseline_findings),
        "inference_seconds": baseline_s,
    }

    manual_baseline_slot = {
        "experiment_id": exp_id,
        "model_id": "human_manual_baseline",
        "status": "pending_human_assessment",
    }

    planned_total = len(llm_runs) + 2
    manifest = {
        "experiment_id": exp_id,
        "architecture": "LLM_ONLY",
        "models": model_ids,
        "seeds": run_seeds,
        "rag_ablation": rag_ablation,
        "planned_runs": planned_total,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "llm_runs": llm_runs,
        "deterministic_baseline": deterministic_baseline_run,
        "manual_baseline": manual_baseline_slot,
        "verification_summaries": verification_summaries,
    }
    (output_dir / "llm_experiment_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

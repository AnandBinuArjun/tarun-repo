"""Research tests for repeated-trial reproducibility and failure preservation."""

from __future__ import annotations

from pathlib import Path

from aipt.benchmark import run_repeated_benchmark
from aipt.ingest import import_ground_truth, import_labels, import_observations
from aipt.split import create_grouped_split

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_benchmark_preserves_ollama_failure_without_fabrication(tmp_path: Path, monkeypatch) -> None:
    # Point Ollama to an unused loopback port so it fails fast and deterministically
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    gt = import_ground_truth(FIXTURES_DIR / "synthetic_ground_truth.json")
    split = create_grouped_split(obs, seed=42)

    out = run_repeated_benchmark(
        obs,
        labels,
        split,
        gt,
        [FIXTURES_DIR / "synthetic_knowledge" / "cwe_reference.json"],
        tmp_path / "res",
        seeds=[42],
        models=["vuln_forest", "vuln_reason"],
    )
    assert len(out["runs"]) == 2
    vr_run = next(r for r in out["runs"] if r["model"] == "vuln_reason")
    assert vr_run["status"] == "blocked_ollama_unavailable"
    assert vr_run["tp"] is None
    assert len(out["failures"]) == 1

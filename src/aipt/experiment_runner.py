"""Preflight validation, BlogHub lab manifest generation, and full workflow runner."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import pandas
import scipy
import sklearn
import torch

from aipt.benchmark import run_repeated_benchmark
from aipt.ingest import import_ground_truth, import_labels, import_observations
from aipt.lab_lifecycle import inspect_bloghub_lab
from aipt.schemas import sha256_hex
from aipt.split import create_grouped_split


def run_preflight(results_dir: Path = Path("results")) -> dict[str, Any]:
    """Inspect environment, dependencies, BlogHub containment, and record honest status."""
    pre_dir = results_dir / "preflight"
    pre_dir.mkdir(parents=True, exist_ok=True)

    docker_ok = shutil.which("docker") is not None
    ollama_cli_ok = shutil.which("ollama") is not None
    psql_ok = shutil.which("psql") is not None

    ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    ollama_http_ok = False
    ollama_models: list[str] = []
    try:
        with httpx.Client(timeout=2.0, follow_redirects=False, trust_env=False) as client:
            r = client.get(f"{ollama_url}/api/tags")
            if r.status_code == 200:
                ollama_http_ok = True
                ollama_models = [m.get("name", "") for m in r.json().get("models", [])]
    except Exception:
        ollama_http_ok = False

    lab_status = inspect_bloghub_lab()
    disk = shutil.disk_usage(".")

    env_info: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "os": platform.platform(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        "packages": {
            "torch": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
            "scikit_learn": sklearn.__version__,
            "pandas": pandas.__version__,
            "scipy": scipy.__version__,
            "matplotlib_installed": importlib.util.find_spec("matplotlib") is not None,
            "openpyxl_installed": importlib.util.find_spec("openpyxl") is not None,
        },
        "services": {
            "docker_cli": docker_ok,
            "postgresql_cli": psql_ok,
            "ollama_cli": ollama_cli_ok,
            "ollama_daemon_reachable": ollama_http_ok,
            "ollama_models": ollama_models,
        },
        "bloghub_lab": asdict(lab_status),
        "blockers": [
            *([] if docker_ok else ["Docker CLI unavailable: live BlogHub container execution blocked."]),
            *([] if ollama_http_ok else ["Ollama daemon unreachable on 127.0.0.1:11434: live VulnReason LLM inference blocked."]),
            *([] if psql_ok else ["PostgreSQL CLI unavailable: using SQLite fallback locally."]),
        ],
    }

    (pre_dir / "environment.json").write_text(json.dumps(env_info, indent=2), encoding="utf-8")
    md_lines = [
        "# Preflight Validation Report",
        "",
        f"- **Timestamp (UTC)**: {env_info['timestamp_utc']}",
        f"- **OS / Python**: {env_info['os']} / Python {env_info['python_version']}",
        f"- **CPU / CUDA / Disk Free**: {env_info['cpu_count']} cores / CUDA={env_info['packages']['cuda_available']} / {env_info['disk_free_gb']} GB",
        f"- **PyTorch / scikit-learn / pandas**: {torch.__version__} / {sklearn.__version__} / {pandas.__version__}",
        f"- **Docker CLI**: `{docker_ok}`",
        f"- **PostgreSQL CLI**: `{psql_ok}`",
        f"- **Ollama CLI / Daemon**: `{ollama_cli_ok}` / `{ollama_http_ok}`",
        f"- **BlogHub Containment Config**: `{lab_status.containment_ok}` (`{lab_status.target_url}`)",
        "",
        "## Blockers",
        *[f"- {b}" for b in (env_info["blockers"] or ["None"])],
    ]
    (pre_dir / "PREFLIGHT_REPORT.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return env_info


def prepare_lab_manifests(results_dir: Path = Path("results")) -> dict[str, Any]:
    """Generate BlogHub lab and snapshot manifests from current verified files."""
    lab_dir = results_dir / "lab"
    lab_dir.mkdir(parents=True, exist_ok=True)
    status = inspect_bloghub_lab()
    compose_path = Path("bloghub-lab-master/source/docker-compose.yml")
    compose_sha = sha256_hex(compose_path.read_bytes()) if compose_path.exists() else None

    containment_status = (
        "RUNTIME_CONTAINMENT_VERIFIED"
        if status.runtime_containment_verified
        else ("RUNTIME_NOT_AVAILABLE" if shutil.which("docker") is None else "CONTAINMENT_FAILED")
    )
    lab_manifest = {
        "lab_id": status.lab_id,
        "target_url": status.target_url,
        "reserved_api_port": status.reserved_api_port,
        "compose_sha256": compose_sha,
        "containment_ok": status.containment_ok,
        "runtime_containment_verified": status.runtime_containment_verified,
        "containment_status": containment_status,
        "docker_runtime_started": status.runtime_containment_verified,
        "blocker": "Docker unavailable on host" if shutil.which("docker") is None else None,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    snap_manifest = asdict(status.snapshot)
    (lab_dir / "lab_manifest.json").write_text(json.dumps(lab_manifest, indent=2), encoding="utf-8")
    (lab_dir / "snapshot_manifest.json").write_text(json.dumps(snap_manifest, indent=2), encoding="utf-8")
    (lab_dir / "LAB_VALIDATION_REPORT.md").write_text(
        f"# BlogHub Lab Validation Report\n\n- **Lab ID**: `{status.lab_id}`\n- **Compose Loopback Bound**: `{status.compose_loopback_bound}`\n"
        f"- **Internal Network Isolated**: `{status.compose_internal_network}`\n- **Seeded DB Snapshot SHA-256**: `{status.snapshot.sha256}`\n"
        f"- **Docker Runtime Status**: `{'blocked (Docker not installed)' if lab_manifest['blocker'] else 'available'}`\n",
        encoding="utf-8",
    )
    return {"lab_manifest": lab_manifest, "snapshot_manifest": snap_manifest}


VALID_EXECUTION_MODES = {"synthetic_smoke", "synthetic_demo", "real_bloghub", "final_comparison"}

MODE_PROVENANCE = {
    "synthetic_smoke": "SYNTHETIC_SMOKE_ONLY",
    "synthetic_demo": "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE",
    "real_bloghub": "REAL_BLOGHUB_EXPERIMENT",
    "final_comparison": "REAL_BLOGHUB_EXPERIMENT",
}


def execute_bloghub_workflow(
    observations_path: Path,
    labels_path: Path,
    ground_truth_path: Path,
    corpus_files: list[Path],
    results_dir: Path = Path("results"),
    *,
    seeds: list[int] | None = None,
    mode: str = "synthetic_smoke",
    manual_baseline_path: Path | None = None,
    reviews_path: Path | None = None,
) -> dict[str, Any]:
    """Run preflight, lab manifests, import, split, and repeated model benchmark.

    Modes:
      - 'synthetic_smoke': Software/CI smoke verification (watermarked SYNTHETIC_SMOKE_ONLY).
      - 'synthetic_demo': Isolated synthetic demonstration (watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE).
      - 'real_bloghub': Real BlogHub evaluation (fails closed if any observation is synthetic or runtime containment fails).
      - 'final_comparison': Real BlogHub + locked manual baseline + verified human reviews.
    """
    if mode not in VALID_EXECUTION_MODES:
        raise ValueError(f"Unsupported execution mode: {mode!r}")

    env_info = run_preflight(results_dir)
    lab_info = prepare_lab_manifests(results_dir)
    is_real_mode = mode in {"real_bloghub", "final_comparison"}

    if is_real_mode and not lab_info["lab_manifest"].get("runtime_containment_verified", False):
        raise RuntimeError(
            f"Mode {mode!r} blocked: BlogHub runtime containment not verified "
            f"(status={lab_info['lab_manifest'].get('containment_status')})"
        )

    obs_res = import_observations(observations_path, bloghub_only=is_real_mode)
    if not obs_res.accepted:
        raise ValueError(f"No valid observations accepted for mode={mode!r} (rejected={len(obs_res.rejected)})")
    has_synthetic = any(o.is_synthetic for o in obs_res.accepted)
    if is_real_mode and has_synthetic:
        raise ValueError(f"Mode {mode!r} refuses synthetic observations")

    manual_baseline_data: dict[str, Any] | None = None
    reviews_data: list[dict[str, Any]] | None = None
    if mode == "final_comparison":
        if manual_baseline_path is None or not manual_baseline_path.exists():
            raise ValueError("Mode 'final_comparison' requires an existing locked --manual-baseline JSON file")
        manual_baseline_data = json.loads(manual_baseline_path.read_text(encoding="utf-8"))
        if not manual_baseline_data.get("locked", False):
            raise ValueError("Mode 'final_comparison' requires a locked manual baseline (locked=true)")
        if reviews_path is None or not reviews_path.exists():
            raise ValueError("Mode 'final_comparison' requires an existing verified --reviews JSON file")
        raw_reviews = json.loads(reviews_path.read_text(encoding="utf-8"))
        reviews_data = raw_reviews.get("reviews", raw_reviews) if isinstance(raw_reviews, dict) else raw_reviews
        if not reviews_data:
            raise ValueError("Mode 'final_comparison' requires non-empty verified review records")
    elif manual_baseline_path is not None and manual_baseline_path.exists():
        manual_baseline_data = json.loads(manual_baseline_path.read_text(encoding="utf-8"))
    if mode != "final_comparison" and reviews_path is not None and reviews_path.exists():
        raw_reviews = json.loads(reviews_path.read_text(encoding="utf-8"))
        reviews_data = raw_reviews.get("reviews", raw_reviews) if isinstance(raw_reviews, dict) else raw_reviews

    valid_ids = {o.observation_id for o in obs_res.accepted}
    labels, _ = import_labels(labels_path, valid_ids)
    gt = import_ground_truth(ground_truth_path)
    split = create_grouped_split(obs_res.accepted, seed=42)
    if is_real_mode and not split.test_groups:
        raise ValueError(f"Mode {mode!r} requires a non-empty held-out test partition")

    bench = run_repeated_benchmark(
        obs_res.accepted,
        labels,
        split,
        gt,
        corpus_files,
        results_dir,
        seeds=seeds,
    )
    provenance = MODE_PROVENANCE[mode]
    exp_manifest_path = results_dir / "experiments" / "experiment_manifest.json"
    exp_manifest = json.loads(exp_manifest_path.read_text(encoding="utf-8")) if exp_manifest_path.exists() else {}
    exp_manifest.update(
        {
            "mode": mode,
            "provenance": provenance,
            "experiment_id": bench["experiment_id"],
            "is_synthetic": not is_real_mode,
            "preflight": env_info,
            "lab_manifest": lab_info["lab_manifest"],
            "snapshot_manifest": lab_info["snapshot_manifest"],
            "split_manifest": split.model_dump(mode="json"),
            "manual_baseline": manual_baseline_data,
            "reviews": reviews_data,
            "failures": bench["failures"],
        }
    )
    exp_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    exp_manifest_path.write_text(json.dumps(exp_manifest, indent=2), encoding="utf-8")

    return {
        "mode": mode,
        "provenance": provenance,
        "preflight": env_info,
        "lab": lab_info,
        "split_manifest": split.model_dump(mode="json"),
        "manual_baseline": manual_baseline_data,
        "reviews": reviews_data,
        "benchmark": bench,
    }

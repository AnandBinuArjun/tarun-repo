"""Repeated-trial sequential benchmark runner for VulnForest, VulnNeural, and VulnReason.

Randomizes model order per seed, measures high-resolution timing and resources,
preserves failures honestly, and never substitutes stubs for real Ollama inference.
"""

from __future__ import annotations

import csv
import json
import random
from dataclasses import asdict
from pathlib import Path
from typing import Any
from uuid import uuid4

from aipt.evaluate import evaluate_findings
from aipt.inference import predict_vuln_reason
from aipt.rag import build_faiss_index
from aipt.resource_monitor import monitor_resources
from aipt.schemas import GroundTruthRecord, LabelRecord, Observation, SplitManifest, SplitName
from aipt.timing import ExperimentTimer, compute_timing_stats
from aipt.train_forest import predict_vuln_forest, train_vuln_forest
from aipt.train_neural import predict_vuln_neural, train_vuln_neural

DEFAULT_SEEDS = [42, 101, 202, 303, 404]


def _write_findings_csv(path: Path, findings: list[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["finding_id", "run_id", "canonical_key", "cwe", "severity", "confidence", "abstained", "model_version", "rationale"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for f in findings:
            d = f.model_dump(mode="json")
            w.writerow({k: d.get(k) for k in fields})


def run_repeated_benchmark(
    observations: list[Observation],
    labels: list[LabelRecord],
    split_manifest: SplitManifest,
    ground_truth: list[GroundTruthRecord],
    corpus_files: list[Path],
    results_dir: Path,
    *,
    seeds: list[int] | None = None,
    models: list[str] | None = None,
    max_neural_epochs: int = 30,
) -> dict[str, Any]:
    """Execute repeated seeded trials sequentially with randomized model order."""
    seed_list = seeds or list(DEFAULT_SEEDS)
    model_list = models or ["vuln_forest", "vuln_neural", "vuln_reason"]
    test_obs = [
        o for o in observations if split_manifest.observation_splits.get(str(o.observation_id)) == SplitName.TEST
    ]
    if not test_obs:
        raise ValueError("Held-out test partition is empty; refusing to fall back to train/validation observations")

    exp_id = uuid4()
    all_runs: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    latest_artifacts: dict[str, Any] = {}

    rag_index_dir = results_dir / "vulnreason" / "rag_index"
    rag_timer = ExperimentTimer()
    with rag_timer.measure("rag_indexing"):
        corpus_manifest = build_faiss_index(corpus_files, rag_index_dir)
    rag_idx_time = rag_timer.records[-1].duration_seconds

    for seed in seed_list:
        order = list(model_list)
        random.Random(seed).shuffle(order)

        for model_name in order:
            timer = ExperimentTimer()
            run_record: dict[str, Any] = {
                "experiment_id": str(exp_id),
                "seed": seed,
                "model": model_name,
                "execution_order": order,
                "observations_processed": len(test_obs),
                "is_synthetic": any(o.is_synthetic for o in observations),
            }

            if model_name == "vuln_forest":
                art_dir = results_dir / "vulnforest" / f"seed_{seed}"
                with monitor_resources() as res_train, timer.measure("training"):
                    f_man = train_vuln_forest(observations, labels, split_manifest, art_dir, seed=seed)
                with monitor_resources() as res_inf, timer.measure("inference"):
                    run_obj, _, findings = predict_vuln_forest(test_obs, art_dir, exp_id)
                summary = evaluate_findings(findings, ground_truth, observation_count=len(test_obs))

                run_record.update({
                    "run_id": str(run_obj.run_id),
                    "status": "completed",
                    "training_seconds": timer.records[0].duration_seconds,
                    "inference_seconds": timer.records[1].duration_seconds,
                    "peak_memory_mb": res_inf[0].peak_traced_memory_mb,
                    "cpu_utilization_pct": res_inf[0].cpu_utilization_pct,
                    "gpu_memory_mb": res_inf[0].peak_gpu_memory_mb,
                    **summary.__dict__,
                })
                latest_artifacts["vuln_forest"] = {
                    "manifest": asdict(f_man),
                    "findings": [f.model_dump(mode="json") for f in findings],
                    "timing": timer.to_dict(),
                    "resource": asdict(res_inf[0]),
                    "train_resource": asdict(res_train[0]),
                }

            elif model_name == "vuln_neural":
                art_dir = results_dir / "vulnneural" / f"seed_{seed}"
                with monitor_resources() as res_train, timer.measure("training"):
                    n_man = train_vuln_neural(
                        observations, labels, split_manifest, art_dir, seed=seed, max_epochs=max_neural_epochs, device="cpu"
                    )
                with monitor_resources() as res_inf, timer.measure("inference"):
                    run_obj, _, findings = predict_vuln_neural(test_obs, art_dir, exp_id, device="cpu")
                summary = evaluate_findings(findings, ground_truth, observation_count=len(test_obs))

                run_record.update({
                    "run_id": str(run_obj.run_id),
                    "status": "completed",
                    "training_seconds": timer.records[0].duration_seconds,
                    "inference_seconds": timer.records[1].duration_seconds,
                    "peak_memory_mb": res_inf[0].peak_traced_memory_mb,
                    "cpu_utilization_pct": res_inf[0].cpu_utilization_pct,
                    "gpu_memory_mb": res_inf[0].peak_gpu_memory_mb,
                    **summary.__dict__,
                })
                latest_artifacts["vuln_neural"] = {
                    "manifest": asdict(n_man),
                    "findings": [f.model_dump(mode="json") for f in findings],
                    "timing": timer.to_dict(),
                    "resource": asdict(res_inf[0]),
                    "train_resource": asdict(res_train[0]),
                }

            elif model_name == "vuln_reason":
                # Must use real Ollama; never StubLocalTransport in benchmark
                with monitor_resources() as res_inf, timer.measure("inference"):
                    run_obj, raw_preds, findings, vr_stats = predict_vuln_reason(
                        test_obs, exp_id, index_dir=rag_index_dir, top_k=5, retrieval_off=False
                    )
                inf_s = timer.records[-1].duration_seconds
                all_failed = len(raw_preds) > 0 and all(not rp.payload.get("parsed_ok", False) for rp in raw_preds)
                if all_failed:
                    err_reason = raw_preds[0].payload.get("failure_reason", "Ollama unavailable")
                    status_str = "blocked_ollama_unavailable"
                    failures.append({"seed": seed, "model": "vuln_reason", "elapsed_s": inf_s, "reason": err_reason})
                    run_record.update({
                        "run_id": str(run_obj.run_id),
                        "status": status_str,
                        "training_seconds": 0.0,
                        "inference_seconds": inf_s,
                        "peak_memory_mb": res_inf[0].peak_traced_memory_mb,
                        "cpu_utilization_pct": res_inf[0].cpu_utilization_pct,
                        "gpu_memory_mb": res_inf[0].peak_gpu_memory_mb,
                        "error": err_reason,
                        "tp": None,
                        "fp": None,
                        "fn": None,
                        "precision": None,
                        "recall": None,
                        "f1": None,
                        "coverage": None,
                        "total_candidates": 0,
                    })
                else:
                    summary = evaluate_findings(findings, ground_truth, observation_count=len(test_obs))
                    run_record.update({
                        "run_id": str(run_obj.run_id),
                        "status": "completed",
                        "training_seconds": 0.0,
                        "inference_seconds": inf_s,
                        "peak_memory_mb": res_inf[0].peak_traced_memory_mb,
                        "cpu_utilization_pct": res_inf[0].cpu_utilization_pct,
                        "gpu_memory_mb": res_inf[0].peak_gpu_memory_mb,
                        **summary.__dict__,
                    })
                latest_artifacts["vuln_reason"] = {
                    "corpus_manifest": asdict(corpus_manifest),
                    "rag_indexing_seconds": rag_idx_time,
                    "findings": [f.model_dump(mode="json") for f in findings],
                    "timing": timer.to_dict(),
                    "resource": asdict(res_inf[0]),
                    "token_usage": {
                        "prompt_tokens": vr_stats.prompt_tokens,
                        "completion_tokens": vr_stats.completion_tokens,
                        "invalid_schema_count": vr_stats.invalid_schema_count,
                        "unsupported_evidence_count": vr_stats.unsupported_evidence_count,
                        "hallucinated_doc_id_count": vr_stats.hallucinated_doc_id_count,
                    },
                    "runtime_settings": vr_stats.runtime_settings,
                    "status": run_record["status"],
                }

            all_runs.append(run_record)

    _persist_model_outputs(results_dir, latest_artifacts)
    _persist_experiment_tables(results_dir, exp_id, seed_list, all_runs, failures)
    return {"experiment_id": str(exp_id), "runs": all_runs, "failures": failures, "artifacts": latest_artifacts}


def _persist_model_outputs(results_dir: Path, latest: dict[str, Any]) -> None:
    if "vuln_forest" in latest:
        d = results_dir / "vulnforest"
        d.mkdir(parents=True, exist_ok=True)
        vf = latest["vuln_forest"]
        (d / "findings.json").write_text(json.dumps(vf["findings"], indent=2), encoding="utf-8")
        (d / "timing.json").write_text(json.dumps(vf["timing"], indent=2), encoding="utf-8")
        (d / "resource_usage.json").write_text(json.dumps(vf["resource"], indent=2), encoding="utf-8")
        (d / "model_manifest.json").write_text(json.dumps(vf["manifest"], indent=2), encoding="utf-8")
        (d / "VULNFOREST_REPORT.md").write_text(
            f"# VulnForest Report\n\n- Features: {vf['manifest']['feature_count']}\n- Candidates: {len(vf['findings'])}\n- Inference Time (s): {vf['resource']['wall_seconds']}\n",
            encoding="utf-8",
        )
        _write_findings_csv_dicts(d / "findings.csv", vf["findings"])

    if "vuln_neural" in latest:
        d = results_dir / "vulnneural"
        d.mkdir(parents=True, exist_ok=True)
        vn = latest["vuln_neural"]
        (d / "findings.json").write_text(json.dumps(vn["findings"], indent=2), encoding="utf-8")
        (d / "timing.json").write_text(json.dumps(vn["timing"], indent=2), encoding="utf-8")
        (d / "resource_usage.json").write_text(json.dumps(vn["resource"], indent=2), encoding="utf-8")
        (d / "model_manifest.json").write_text(json.dumps(vn["manifest"], indent=2), encoding="utf-8")
        _write_findings_csv_dicts(d / "findings.csv", vn["findings"])
        curves = vn["manifest"]["learning_curves"]
        with (d / "training_history.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["epoch", "train_loss", "val_loss"])
            for idx, (tl, vl) in enumerate(zip(curves["train_loss"], curves["val_loss"]), start=1):
                w.writerow([idx, tl, vl])
        (d / "VULNNEURAL_REPORT.md").write_text(
            f"# VulnNeural Report\n\n- Device: {vn['manifest']['device']}\n- Epochs: {vn['manifest']['epochs_ran']}\n- Best Val Loss: {vn['manifest']['best_val_loss']}\n- Candidates: {len(vn['findings'])}\n",
            encoding="utf-8",
        )

    if "vuln_reason" in latest:
        d = results_dir / "vulnreason"
        d.mkdir(parents=True, exist_ok=True)
        vr = latest["vuln_reason"]
        (d / "findings.json").write_text(json.dumps(vr["findings"], indent=2), encoding="utf-8")
        (d / "timing.json").write_text(json.dumps(vr["timing"], indent=2), encoding="utf-8")
        (d / "token_usage.json").write_text(json.dumps(vr["token_usage"], indent=2), encoding="utf-8")
        (d / "resource_usage.json").write_text(json.dumps(vr["resource"], indent=2), encoding="utf-8")
        (d / "corpus_manifest.json").write_text(json.dumps(vr["corpus_manifest"], indent=2), encoding="utf-8")
        _write_findings_csv_dicts(d / "findings.csv", vr["findings"])
        (d / "VULNREASON_REPORT.md").write_text(
            f"# VulnReason Report\n\n- Status: `{vr['status']}`\n- RAG Indexing (s): {vr['rag_indexing_seconds']}\n- Invalid Schema / Outage Count: {vr['token_usage']['invalid_schema_count']}\n",
            encoding="utf-8",
        )


def _write_findings_csv_dicts(path: Path, findings: list[dict[str, Any]]) -> None:
    fields = ["finding_id", "run_id", "canonical_key", "cwe", "severity", "confidence", "abstained", "model_version", "rationale"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for f in findings:
            w.writerow({k: f.get(k) for k in fields})


def _persist_experiment_tables(
    results_dir: Path,
    exp_id: Any,
    seeds: list[int],
    all_runs: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> None:
    exp_dir = results_dir / "experiments"
    exp_dir.mkdir(parents=True, exist_ok=True)
    (exp_dir / "all_runs.json").write_text(json.dumps({"experiment_id": str(exp_id), "runs": all_runs}, indent=2), encoding="utf-8")

    if all_runs:
        keys = ["run_id", "model", "seed", "status", "training_seconds", "inference_seconds", "peak_memory_mb", "cpu_utilization_pct", "total_candidates", "tp", "fp", "fn", "precision", "recall", "f1", "coverage"]
        with (exp_dir / "all_runs.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            for r in all_runs:
                w.writerow({k: r.get(k) for k in keys})

    timing_by_model: dict[str, Any] = {}
    for m in sorted({r["model"] for r in all_runs}):
        durs = [r["inference_seconds"] for r in all_runs if r["model"] == m and r.get("inference_seconds") is not None]
        timing_by_model[m] = compute_timing_stats(durs)

    (exp_dir / "experiment_manifest.json").write_text(
        json.dumps(
            {
                "experiment_id": str(exp_id),
                "seeds": seeds,
                "total_runs": len(all_runs),
                "failures": failures,
                "timing_summary_by_model": timing_by_model,
                "note": "Repeated runs measure consistency; they are not independent target samples.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )

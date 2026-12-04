"""AIPT-RF Command Line Interface."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID, uuid4

import click

from aipt import __version__
from aipt.diagnose import diagnose_files
from aipt.evaluate import evaluate_findings
from aipt.features import DeterministicRuleBaseline
from aipt.ingest import import_ground_truth, import_labels, import_observations, ingest_manual_baseline
from aipt.inference import predict_vuln_reason
from aipt.rag import build_faiss_index
from aipt.schemas import Finding, LabelRecord, Observation, SplitManifest
from aipt.split import create_grouped_split
from aipt.train_forest import predict_vuln_forest, train_vuln_forest
from aipt.train_neural import predict_vuln_neural, train_vuln_neural


def _load_observations(obs_path: Path) -> list[Observation]:
    raw = json.loads(obs_path.read_text(encoding="utf-8"))
    items = raw.get("observations") if isinstance(raw, dict) else raw
    return [Observation.model_validate(item) for item in items]


def _load_labels(labels_path: Path) -> list[LabelRecord]:
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    items = raw.get("labels") if isinstance(raw, dict) else raw
    return [LabelRecord.model_validate(item) for item in items]


@click.group()
@click.version_option(version=__version__, prog_name="aipt")
def main() -> None:
    """AIPT-RF: Offline reproducible security evidence analysis CLI."""


@main.command("version")
def version_cmd() -> None:
    """Print AIPT-RF version."""
    click.echo(f"aipt-rf {__version__}")


@main.command("import")
@click.option("--observations", "obs_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--labels", "labels_path", type=click.Path(exists=True, path_type=Path), required=False)
@click.option("--out", "out_dir", type=click.Path(path_type=Path), default=Path("data/processed"))
def import_cmd(obs_path: Path, labels_path: Path | None, out_dir: Path) -> None:
    """Import and validate sanitised observations (and optional labels)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    res = import_observations(obs_path)
    (out_dir / "observations.json").write_text(
        json.dumps([o.model_dump(mode="json") for o in res.accepted], indent=2),
        encoding="utf-8",
    )
    click.echo(
        f"Imported {len(res.accepted)} observations (rejected={len(res.rejected)}, "
        f"duplicates={res.duplicates_skipped}, batch_sha256={res.batch_sha256[:12]}...)"
    )
    if labels_path is not None:
        valid_ids = {o.observation_id for o in res.accepted}
        lbls, rej = import_labels(labels_path, valid_ids)
        (out_dir / "labels.json").write_text(json.dumps([l.model_dump(mode="json") for l in lbls], indent=2), encoding="utf-8")
        click.echo(f"Imported {len(lbls)} labels (rejected={len(rej)})")


@main.command("split")
@click.option("--observations", "obs_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--seed", type=int, default=42)
@click.option("--group-by", type=str, default="family_id")
@click.option("--out", "out_path", type=click.Path(path_type=Path), default=Path("data/splits/split_manifest.json"))
def split_cmd(obs_path: Path, seed: int, group_by: str, out_path: Path) -> None:
    """Create a frozen grouped train/validation/test split manifest."""
    observations = _load_observations(obs_path)
    manifest = create_grouped_split(observations, seed=seed, group_by=group_by)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    click.echo(
        f"Split manifest saved to {out_path} (hash={manifest.manifest_hash[:12]}..., "
        f"train={len(manifest.train_groups)}, val={len(manifest.validation_groups)}, test={len(manifest.test_groups)})"
    )


@main.command("manual-import")
@click.option("--submission", "sub_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--observations", "obs_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--experiment-id", type=str, required=True)
@click.option("--out", "out_dir", type=click.Path(path_type=Path), default=Path("artifacts/manual"))
def manual_import_cmd(sub_path: Path, obs_path: Path, experiment_id: str, out_dir: Path) -> None:
    """Ingest a locked manual baseline submission."""
    valid_ids = {o.observation_id for o in _load_observations(obs_path)}
    sub, run, _, findings = ingest_manual_baseline(sub_path, UUID(experiment_id), valid_ids)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"run_{run.run_id}.json").write_text(run.model_dump_json(indent=2), encoding="utf-8")
    (out_dir / f"findings_{run.run_id}.json").write_text(
        json.dumps([f.model_dump(mode="json") for f in findings], indent=2), encoding="utf-8"
    )
    click.echo(f"Manual baseline ingested: run_id={run.run_id}, findings={len(findings)}, active_s={sub.active_seconds}")


@main.command("build-index")
@click.option("--corpus", "corpus_files", type=click.Path(exists=True, path_type=Path), multiple=True, required=True)
@click.option("--out", "index_dir", type=click.Path(path_type=Path), default=Path("artifacts/rag_index"))
def build_index_cmd(corpus_files: tuple[Path, ...], index_dir: Path) -> None:
    """Build local FAISS index over defensive CWE/CVE documentation."""
    manifest = build_faiss_index(list(corpus_files), index_dir)
    click.echo(f"Built FAISS index: docs={manifest.document_count}, chunks={manifest.chunk_count}, sha={manifest.index_sha256[:12]}...")


@main.command("train")
@click.option("--model", "model_name", type=click.Choice(["forest", "neural"]), required=True)
@click.option("--observations", "obs_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--labels", "labels_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--split", "split_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--seed", type=int, default=42)
@click.option("--out", "artifact_dir", type=click.Path(path_type=Path), required=True)
def train_cmd(model_name: str, obs_path: Path, labels_path: Path, split_path: Path, seed: int, artifact_dir: Path) -> None:
    """Train VulnForest or VulnNeural on frozen training split."""
    obs = _load_observations(obs_path)
    lbls = _load_labels(labels_path)
    split = SplitManifest.model_validate_json(split_path.read_text(encoding="utf-8"))
    if model_name == "forest":
        m = train_vuln_forest(obs, lbls, split, artifact_dir, seed=seed)
        click.echo(f"Trained {m.model_version}: features={m.feature_count}, sha={m.pipeline_sha256[:12]}...")
    else:
        m = train_vuln_neural(obs, lbls, split, artifact_dir, seed=seed)
        click.echo(f"Trained {m.model_version}: epochs={m.epochs_ran}, best_val_loss={m.best_val_loss}, sha={m.state_dict_sha256[:12]}...")


@main.command("predict")
@click.option("--model", "model_name", type=click.Choice(["forest", "neural", "rag", "rules"]), required=True)
@click.option("--observations", "obs_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--artifact-dir", type=click.Path(exists=True, path_type=Path), required=False)
@click.option("--retrieval-off", is_flag=True, default=False, help="Ablation flag for VulnReason without RAG.")
@click.option("--out", "out_dir", type=click.Path(path_type=Path), default=Path("artifacts/predictions"))
def predict_cmd(model_name: str, obs_path: Path, artifact_dir: Path | None, retrieval_off: bool, out_dir: Path) -> None:
    """Run inference for forest, neural, rag, or deterministic rules."""
    obs = _load_observations(obs_path)
    exp_id = uuid4()
    if model_name == "rules":
        run, raw_preds, findings = DeterministicRuleBaseline().predict(obs, exp_id)
    elif model_name == "forest":
        assert artifact_dir is not None, "--artifact-dir required for forest"
        run, raw_preds, findings = predict_vuln_forest(obs, artifact_dir, exp_id)
    elif model_name == "neural":
        assert artifact_dir is not None, "--artifact-dir required for neural"
        run, raw_preds, findings = predict_vuln_neural(obs, artifact_dir, exp_id)
    else:
        run, raw_preds, findings, _ = predict_vuln_reason(
            obs, exp_id, index_dir=artifact_dir, retrieval_off=retrieval_off
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"run_{run.run_id}.json").write_text(run.model_dump_json(indent=2), encoding="utf-8")
    (out_dir / f"raw_{run.run_id}.json").write_text(
        json.dumps([r.model_dump(mode="json") for r in raw_preds], indent=2), encoding="utf-8"
    )
    (out_dir / f"findings_{run.run_id}.json").write_text(
        json.dumps([f.model_dump(mode="json") for f in findings], indent=2), encoding="utf-8"
    )
    click.echo(f"Predicted {model_name}: run_id={run.run_id}, deduplicated_findings={len(findings)}")


@main.command("evaluate")
@click.option("--findings", "findings_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--ground-truth", "gt_path", type=click.Path(exists=True, path_type=Path), required=True)
def evaluate_cmd(findings_path: Path, gt_path: Path) -> None:
    """Evaluate deduplicated findings against frozen ground truth."""
    findings = [Finding.model_validate(item) for item in json.loads(findings_path.read_text(encoding="utf-8"))]
    gt = import_ground_truth(gt_path)
    summary = evaluate_findings(findings, gt)
    click.echo(json.dumps(summary.__dict__, indent=2))


@main.command("diagnose")
@click.option("--findings", "findings_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--ground-truth", "gt_path", type=click.Path(exists=True, path_type=Path), required=True)
def diagnose_cmd(findings_path: Path, gt_path: Path) -> None:
    """Print side-by-side field diffs between predicted findings and ground truth."""
    rep = diagnose_files(findings_path, gt_path)
    click.echo(json.dumps(rep.__dict__, indent=2))


@main.command("run-bloghub")
@click.option("--observations", type=click.Path(exists=True, path_type=Path), default=Path("data/fixtures/synthetic_observations.json"))
@click.option("--labels", type=click.Path(exists=True, path_type=Path), default=Path("data/fixtures/synthetic_labels.json"))
@click.option("--ground-truth", type=click.Path(exists=True, path_type=Path), default=Path("data/fixtures/synthetic_ground_truth.json"))
@click.option("--corpus", type=click.Path(exists=True, path_type=Path), multiple=True, default=(Path("data/fixtures/synthetic_knowledge/cwe_reference.json"),))
@click.option("--results-dir", type=click.Path(path_type=Path), default=Path("results"))
@click.option("--seeds", type=int, multiple=True, default=(42, 101, 202, 303, 404))
def run_bloghub_cmd(
    observations: Path,
    labels: Path,
    ground_truth: Path,
    corpus: tuple[Path, ...],
    results_dir: Path,
    seeds: tuple[int, ...],
) -> None:
    """Execute full BlogHub preflight, repeated seeded benchmark, charts, and reports."""
    from aipt.experiment_runner import execute_bloghub_workflow
    from aipt.report_generator import generate_all_reports
    from aipt.visualizations import generate_all_charts

    res = execute_bloghub_workflow(observations, labels, ground_truth, list(corpus), results_dir, seeds=list(seeds))
    charts = generate_all_charts(res["benchmark"]["runs"], res["benchmark"]["artifacts"], results_dir / "charts")
    reports = generate_all_reports(res, results_dir, is_synthetic=("synthetic" in str(observations).lower()))
    click.echo(f"BlogHub workflow complete: runs={len(res['benchmark']['runs'])}, charts={len(charts)}, reports={len(reports)}")


if __name__ == "__main__":
    main()

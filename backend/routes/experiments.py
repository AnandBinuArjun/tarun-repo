"""Experiment creation, metrics evaluation, and CSV/JSON export routes."""

from __future__ import annotations

import csv
import io
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.evaluate import evaluate_findings, summary_to_metric_records
from aipt.schemas import Finding, GroundTruthRecord, LabelState, Severity
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import (
    AuditEventORM,
    DatasetVersionORM,
    ExperimentORM,
    FindingORM,
    GroundTruthORM,
    MetricORM,
    RunORM,
    SnapshotORM,
    TargetORM,
)

router = APIRouter(prefix="/experiments", tags=["experiments"])


class CreateDatasetRequest(BaseModel):
    manifest_hash: str = Field(min_length=64, max_length=64)
    split_manifest: dict[str, Any]


class CreateExperimentRequest(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    dataset_version_id: str | None = None
    dataset: CreateDatasetRequest | None = None
    protocol: dict[str, Any] = Field(default_factory=dict)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_experiment(
    body: CreateExperimentRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    dataset_id = body.dataset_version_id
    if dataset_id is None:
        if body.dataset is None:
            raise HTTPException(status_code=422, detail="Provide dataset_version_id or dataset")
        existing_ds = db.scalar(
            select(DatasetVersionORM).where(DatasetVersionORM.manifest_hash == body.dataset.manifest_hash)
        )
        if existing_ds is not None:
            dataset_id = existing_ds.id
        else:
            ds = DatasetVersionORM(manifest_hash=body.dataset.manifest_hash, split_manifest=body.dataset.split_manifest)
            db.add(ds)
            db.flush()
            dataset_id = ds.id
    else:
        ds_row = db.get(DatasetVersionORM, dataset_id)
        if ds_row is None:
            raise HTTPException(status_code=404, detail="DatasetVersion not found")

    exp = ExperimentORM(name=body.name, dataset_id=dataset_id, protocol=body.protocol)
    db.add(exp)
    db.flush()
    db.add(AuditEventORM(actor=role.value, action="experiments.create", object_id=exp.id, details={"name": exp.name}))
    db.commit()
    return {"experiment_id": exp.id, "dataset_id": dataset_id, "name": exp.name}


@router.get("")
def list_experiments(
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.scalars(select(ExperimentORM)).all()
    return {
        "items": [
            {
                "experiment_id": r.id,
                "name": r.name,
                "dataset_id": r.dataset_id,
                "protocol": r.protocol,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/{experiment_id}/metrics")
def get_experiment_metrics(
    experiment_id: str,
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exp = db.get(ExperimentORM, experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="Experiment not found")

    runs = db.scalars(select(RunORM).where(RunORM.experiment_id == experiment_id)).all()
    gt_rows = db.scalars(select(GroundTruthORM)).all()
    snap_rows = {s.id: s for s in db.scalars(select(SnapshotORM)).all()}
    target_rows = {t.id: t for t in db.scalars(select(TargetORM)).all()}

    gt_records: list[GroundTruthRecord] = []
    for g in gt_rows:
        snap = snap_rows.get(g.snapshot_id)
        targ = target_rows.get(snap.target_id) if snap else None
        gt_records.append(
            GroundTruthRecord(
                truth_id=UUID(g.id),
                target_alias=targ.alias if targ else "unknown",
                snapshot_id=snap.version if snap else "unknown",
                component=g.canonical_key.split("|")[2] if "|" in g.canonical_key else "unknown",
                location=g.canonical_key.split("|")[3] if "|" in g.canonical_key else "unknown",
                cwe=g.cwe,
                canonical_key=g.canonical_key,
                state=LabelState(g.state),
                evidence=g.evidence,
                verifier=g.verifier,
                created_at=g.created_at,
            )
        )

    results: list[dict[str, Any]] = []
    for r in runs:
        f_rows = db.scalars(select(FindingORM).where(FindingORM.run_id == r.id)).all()
        findings_list: list[Finding] = []
        for f in f_rows:
            parts = f.canonical_key.split("|")
            findings_list.append(
                Finding(
                    finding_id=UUID(f.id),
                    run_id=UUID(f.run_id),
                    target_alias=parts[0] if len(parts) >= 5 else "unknown",
                    snapshot_id=parts[1] if len(parts) >= 5 else "unknown",
                    component=parts[2] if len(parts) >= 5 else "unknown",
                    location=parts[3] if len(parts) >= 5 else "unknown",
                    cwe=f.cwe,
                    cve=f.cve,
                    severity=Severity(f.severity),
                    confidence=f.confidence,
                    evidence_ids=[UUID(r.id)] if not f.abstained else [],
                    rationale=f.rationale,
                    abstained=f.abstained,
                    model_version=r.method,
                    canonical_key=f.canonical_key,
                )
            )
        summary = evaluate_findings(findings_list, gt_records)
        metric_recs = summary_to_metric_records(summary, UUID(experiment_id), UUID(r.id))
        for mr in metric_recs:
            db.add(
                MetricORM(
                    experiment_id=experiment_id,
                    run_id=r.id,
                    name=mr.name,
                    value=mr.value,
                    denominator=mr.denominator,
                    scope=mr.scope,
                )
            )
        results.append({"run_id": r.id, "method": r.method, "summary": summary.__dict__})

    db.commit()
    return {"experiment_id": experiment_id, "runs": results}


@router.get("/{experiment_id}/export")
def export_experiment(
    experiment_id: str,
    fmt: str = Query(default="json", pattern="^(json|csv)$"),
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
):
    metrics_data = get_experiment_metrics(experiment_id, role=role, db=db)
    db.add(AuditEventORM(actor=role.value, action="experiments.export", object_id=experiment_id, details={"fmt": fmt}))
    db.commit()

    if fmt == "json":
        return metrics_data

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["experiment_id", "run_id", "method", "tp", "fp", "fn", "pending_review", "unknown_matched", "precision", "candidate_precision_lower_bound", "recall", "f1", "fdr", "coverage", "abstention_rate"])
    for item in metrics_data["runs"]:
        s = item["summary"]
        writer.writerow([
            experiment_id,
            item["run_id"],
            item["method"],
            s["tp"],
            s["fp"],
            s["fn"],
            s["pending_review"],
            s["unknown_matched"],
            s["precision"],
            s["candidate_precision_lower_bound"],
            s["recall"],
            s["f1"],
            s["false_discovery_rate"],
            s["coverage"],
            s["abstention_rate"],
        ])
    return Response(content=buf.getvalue(), media_type="text/csv")

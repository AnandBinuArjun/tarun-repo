"""Run creation, execution (deterministic rules / stored findings), and paginated findings."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.features import DeterministicRuleBaseline
from aipt.schemas import EvidenceType, Observation, RunMethod, canonical_json_bytes, sha256_hex
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import (
    AuditEventORM,
    EvidenceLinkORM,
    ExperimentORM,
    FindingORM,
    ObservationORM,
    RawPredictionORM,
    RunORM,
    SnapshotORM,
    TargetORM,
)

router = APIRouter(prefix="/runs", tags=["runs"])


class CreateRunRequest(BaseModel):
    experiment_id: str
    method: RunMethod
    model_id: str | None = None
    seed: int | None = 42
    execute_now: bool = Field(default=True)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_run(
    body: CreateRunRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exp = db.get(ExperimentORM, body.experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="Experiment not found")

    run_orm = RunORM(
        experiment_id=body.experiment_id,
        model_id=body.model_id,
        method=body.method.value,
        seed=body.seed,
        status="pending",
    )
    db.add(run_orm)
    db.flush()

    findings_count = 0
    if body.execute_now and body.method == RunMethod.RULE_BASELINE:
        obs_rows = db.scalars(select(ObservationORM)).all()
        snap_rows = {s.id: s for s in db.scalars(select(SnapshotORM)).all()}
        target_rows = {t.id: t for t in db.scalars(select(TargetORM)).all()}

        obs_list: list[Observation] = []
        for o in obs_rows:
            snap = snap_rows[o.snapshot_id]
            targ = target_rows[snap.target_id]
            obs_list.append(
                Observation(
                    observation_id=UUID(o.id),
                    target_alias=targ.alias,
                    snapshot_id=snap.version,
                    family_id=targ.family,
                    evidence_type=EvidenceType(o.type),
                    sanitised_text=o.text,
                    structured_features=o.features,
                    source=o.source,
                    collection_time=o.collection_time,
                    sha256=o.hash,
                    is_synthetic=o.is_synthetic,
                )
            )
        run_rec, raw_preds, findings = DeterministicRuleBaseline().predict(obs_list, UUID(body.experiment_id))
        run_orm.status = "completed"
        run_orm.timing = {"wall_seconds": run_rec.wall_seconds}
        run_orm.finished_at = datetime.now(timezone.utc)

        for rp in raw_preds:
            db.add(
                RawPredictionORM(
                    run_id=run_orm.id,
                    observation_id=str(rp.observation_id) if rp.observation_id else None,
                    payload=rp.payload,
                    hash=sha256_hex(canonical_json_bytes(rp.payload)),
                )
            )
        for f in findings:
            f_orm = FindingORM(
                id=str(f.finding_id),
                run_id=run_orm.id,
                canonical_key=f.canonical_key,
                cwe=f.cwe,
                cve=f.cve,
                severity=f.severity.value,
                confidence=f.confidence,
                rationale=f.rationale,
                abstained=f.abstained,
            )
            db.add(f_orm)
            db.flush()
            for ev_id in f.evidence_ids:
                db.add(EvidenceLinkORM(finding_id=f_orm.id, observation_id=str(ev_id)))
            findings_count += 1

    db.add(AuditEventORM(actor=role.value, action="runs.create", object_id=run_orm.id, details={"method": body.method.value}))
    db.commit()
    return {"run_id": run_orm.id, "status": run_orm.status, "method": run_orm.method, "findings_count": findings_count}


@router.get("/{run_id}")
def get_run(
    run_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run_orm = db.get(RunORM, run_id)
    if run_orm is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return {
        "run_id": run_orm.id,
        "experiment_id": run_orm.experiment_id,
        "method": run_orm.method,
        "seed": run_orm.seed,
        "status": run_orm.status,
        "timing": run_orm.timing,
        "started_at": run_orm.started_at.isoformat(),
        "finished_at": run_orm.finished_at.isoformat() if run_orm.finished_at else None,
    }


@router.get("/{run_id}/findings")
def get_run_findings(
    run_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run_orm = db.get(RunORM, run_id)
    if run_orm is None:
        raise HTTPException(status_code=404, detail="Run not found")

    rows = db.scalars(select(FindingORM).where(FindingORM.run_id == run_id).offset(offset).limit(limit)).all()
    items = []
    for f in rows:
        ev_links = db.scalars(select(EvidenceLinkORM).where(EvidenceLinkORM.finding_id == f.id)).all()
        items.append(
            {
                "finding_id": f.id,
                "run_id": f.run_id,
                "canonical_key": f.canonical_key,
                "cwe": f.cwe,
                "cve": f.cve,
                "severity": f.severity,
                "confidence": f.confidence,
                "rationale": f.rationale,
                "abstained": f.abstained,
                "evidence_ids": [e.observation_id for e in ev_links],
                "model_identity": "blinded" if role == Role.REVIEWER else run_orm.method,
            }
        )
    return {"items": items, "limit": limit, "offset": offset}

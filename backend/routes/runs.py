"""Run creation, unified model execution, cancellation, and paginated findings."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.schemas import RunMethod
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import (
    AuditEventORM,
    EvidenceLinkORM,
    ExperimentORM,
    FindingORM,
    RunORM,
)
from backend.runner import execute_run_by_id, request_cancel

router = APIRouter(prefix="/runs", tags=["runs"])


class CreateRunRequest(BaseModel):
    experiment_id: str
    method: RunMethod
    model_id: str | None = None
    seed: int | None = 42
    artifact_dir: str | None = None
    retrieval_off: bool = Field(default=False)
    idempotency_key: str | None = Field(default=None, max_length=128)
    execute_now: bool = Field(default=True)
    sync_execute: bool = Field(default=True, description="Run inline or via background task.")


@router.post("", status_code=status.HTTP_201_CREATED)
def create_run(
    body: CreateRunRequest,
    background_tasks: BackgroundTasks,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exp = db.get(ExperimentORM, body.experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="Experiment not found")

    if body.idempotency_key:
        existing_runs = db.scalars(select(RunORM).where(RunORM.experiment_id == body.experiment_id)).all()
        for er in existing_runs:
            if (er.timing or {}).get("idempotency_key") == body.idempotency_key:
                return {
                    "run_id": er.id,
                    "status": er.status,
                    "method": er.method,
                    "findings_count": (er.timing or {}).get("findings_count", 0),
                    "idempotent_replay": True,
                }

    run_orm = RunORM(
        experiment_id=body.experiment_id,
        model_id=body.model_id,
        method=body.method.value,
        seed=body.seed,
        status="queued",
        timing={"idempotency_key": body.idempotency_key} if body.idempotency_key else {},
    )
    db.add(run_orm)
    db.flush()
    db.add(AuditEventORM(actor=role.value, action="runs.create", object_id=run_orm.id, details={"method": body.method.value}))
    db.commit()

    if body.execute_now:
        if body.sync_execute:
            execute_run_by_id(run_orm.id, artifact_dir=body.artifact_dir, retrieval_off=body.retrieval_off)
            db.refresh(run_orm)
        else:
            background_tasks.add_task(
                execute_run_by_id, run_orm.id, artifact_dir=body.artifact_dir, retrieval_off=body.retrieval_off
            )

    return {
        "run_id": run_orm.id,
        "status": run_orm.status,
        "method": run_orm.method,
        "findings_count": (run_orm.timing or {}).get("findings_count", 0),
    }


@router.post("/{run_id}/cancel")
def cancel_run(
    run_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    run_orm = db.get(RunORM, run_id)
    if run_orm is None:
        raise HTTPException(status_code=404, detail="Run not found")
    request_cancel(run_id)
    if run_orm.status in {"queued", "running"}:
        run_orm.status = "cancelled"
        db.add(AuditEventORM(actor=role.value, action="runs.cancel", object_id=run_id, details={}))
        db.commit()
    return {"run_id": run_id, "status": run_orm.status}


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

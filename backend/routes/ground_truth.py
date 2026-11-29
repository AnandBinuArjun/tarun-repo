"""Restricted ground-truth routes (reviewer and evaluator roles only)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.schemas import GroundTruthRecord
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM, GroundTruthORM, SnapshotORM, TargetORM

router = APIRouter(prefix="/ground-truth", tags=["ground_truth"])


class GroundTruthBatchRequest(BaseModel):
    records: list[dict[str, Any]] = Field(min_length=1, max_length=1000)


@router.post("", status_code=status.HTTP_201_CREATED)
def upload_ground_truth(
    body: GroundTruthBatchRequest,
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    created = 0
    for item in body.records:
        gt = GroundTruthRecord.model_validate(item)
        target = db.scalar(select(TargetORM).where(TargetORM.alias == gt.target_alias))
        if target is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Target {gt.target_alias!r} not found")
        snap = db.scalar(
            select(SnapshotORM).where(SnapshotORM.target_id == target.id, SnapshotORM.version == gt.snapshot_id)
        )
        if snap is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Snapshot {gt.snapshot_id!r} not found")

        db.add(
            GroundTruthORM(
                id=str(gt.truth_id),
                snapshot_id=snap.id,
                canonical_key=gt.canonical_key,
                cwe=gt.cwe,
                state=gt.state.value,
                evidence=gt.evidence,
                verifier=gt.verifier,
                created_at=gt.created_at,
            )
        )
        created += 1

    db.add(AuditEventORM(actor=role.value, action="ground_truth.upload", object_id="batch", details={"count": created}))
    db.commit()
    return {"created": created}


@router.get("")
def list_ground_truth(
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.scalars(select(GroundTruthORM)).all()
    db.add(AuditEventORM(actor=role.value, action="ground_truth.list", object_id="all", details={"count": len(rows)}))
    db.commit()
    return {
        "items": [
            {
                "truth_id": r.id,
                "snapshot_id": r.snapshot_id,
                "canonical_key": r.canonical_key,
                "cwe": r.cwe,
                "state": r.state,
                "verifier": r.verifier,
            }
            for r in rows
        ]
    }

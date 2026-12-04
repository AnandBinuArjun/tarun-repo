"""Observation import and listing routes."""

from __future__ import annotations

import os
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.ingest import contains_unsanitised_secret
from aipt.schemas import Observation
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM, ObservationORM, SnapshotORM, TargetORM

router = APIRouter(prefix="/observations", tags=["observations"])


class ObservationImportRequest(BaseModel):
    observations: list[dict[str, Any]] = Field(min_length=1, max_length=1000)


@router.post("/import", status_code=status.HTTP_201_CREATED)
def import_observations_endpoint(
    request: Request,
    body: ObservationImportRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    max_bytes = int(os.environ.get("MAX_UPLOAD_BYTES", 5 * 1024 * 1024))
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > max_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Payload too large")

    import_id = str(uuid4())
    accepted = 0
    accepted_synthetic_flags: set[bool] = set()
    rejected: list[dict[str, Any]] = []

    for idx, item in enumerate(body.observations):
        try:
            obs = Observation.model_validate(item)
        except Exception as exc:
            rejected.append({"index": idx, "reason": f"schema_error: {exc}"})
            continue
        if not obs.verify_sha256():
            rejected.append({"index": idx, "reason": "sha256_mismatch"})
            continue
        if contains_unsanitised_secret(obs.sanitised_text):
            rejected.append({"index": idx, "reason": "unsanitised_secret_detected"})
            continue

        if accepted_synthetic_flags and obs.is_synthetic not in accepted_synthetic_flags:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Mixed synthetic and real observations in the same batch are forbidden",
            )
        accepted_synthetic_flags.add(obs.is_synthetic)

        existing_obs = db.scalar(select(ObservationORM).where(ObservationORM.hash == obs.sha256))
        if existing_obs is not None:
            rejected.append({"index": idx, "reason": "duplicate_hash"})
            continue

        target = db.scalar(select(TargetORM).where(TargetORM.alias == obs.target_alias))
        if target is None:
            target = TargetORM(alias=obs.target_alias, family=obs.family_id)
            db.add(target)
            db.flush()

        snap = db.scalar(
            select(SnapshotORM).where(SnapshotORM.target_id == target.id, SnapshotORM.version == obs.snapshot_id)
        )
        if snap is None:
            snap = SnapshotORM(target_id=target.id, version=obs.snapshot_id, hash=obs.sha256)
            db.add(snap)
            db.flush()

        db.add(
            ObservationORM(
                id=str(obs.observation_id),
                snapshot_id=snap.id,
                type=obs.evidence_type.value,
                text=obs.sanitised_text,
                features=obs.structured_features,
                source=obs.source,
                hash=obs.sha256,
                is_synthetic=obs.is_synthetic,
                collection_time=obs.collection_time,
            )
        )
        accepted += 1

    db.add(
        AuditEventORM(
            actor=role.value,
            action="observations.import",
            object_id=import_id,
            details={"accepted": accepted, "rejected": len(rejected)},
        )
    )
    db.commit()
    return {"import_id": import_id, "accepted": accepted, "rejected": len(rejected), "errors": rejected}


@router.get("")
def list_observations(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.scalars(select(ObservationORM).offset(offset).limit(limit)).all()
    return {
        "items": [
            {
                "observation_id": r.id,
                "snapshot_id": r.snapshot_id,
                "type": r.type,
                "text": r.text,
                "features": r.features,
                "source": r.source,
                "sha256": r.hash,
                "is_synthetic": r.is_synthetic,
                "collection_time": r.collection_time.isoformat(),
            }
            for r in rows
        ],
        "limit": limit,
        "offset": offset,
    }

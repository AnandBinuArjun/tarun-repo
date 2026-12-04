"""BlogHub-only lab status, containment verification, and snapshot hash routes."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from aipt.lab_lifecycle import inspect_bloghub_lab
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM

router = APIRouter(prefix="/lab", tags=["lab"])


@router.get("/status")
def get_lab_status(
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
) -> dict[str, Any]:
    """Return read-only BlogHub containment and snapshot state."""
    return asdict(inspect_bloghub_lab())


class VerifySnapshotRequest(BaseModel):
    expected_sha256: str = Field(min_length=64, max_length=64)


@router.post("/snapshots/verify")
def verify_snapshot(
    body: VerifySnapshotRequest,
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Verify BlogHub seeded SQLite snapshot SHA-256 and log audit event."""
    status_obj = inspect_bloghub_lab()
    if not status_obj.snapshot.exists or status_obj.snapshot.sha256 is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="BlogHub snapshot DB not found")
    matched = status_obj.snapshot.sha256 == body.expected_sha256.lower()
    db.add(
        AuditEventORM(
            actor=role.value,
            action="lab.snapshot_verify",
            object_id="bloghub.db",
            details={"matched": matched, "actual_sha256": status_obj.snapshot.sha256},
        )
    )
    db.commit()
    if not matched:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Snapshot SHA-256 mismatch: actual={status_obj.snapshot.sha256}",
        )
    return {"verified": True, "sha256": status_obj.snapshot.sha256, "size_bytes": status_obj.snapshot.size_bytes}

"""Model registry routes for registering and inspecting verified model artifacts."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM, ModelVersionORM

router = APIRouter(prefix="/models", tags=["models"])


class RegisterModelRequest(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    version: str = Field(min_length=1, max_length=128)
    artifact_hash: str = Field(min_length=64, max_length=64)
    config: dict[str, Any] = Field(default_factory=dict)


@router.post("", status_code=status.HTTP_201_CREATED)
def register_model(
    body: RegisterModelRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    m = ModelVersionORM(
        name=body.name,
        version=body.version,
        artifact_hash=body.artifact_hash,
        config=body.config,
    )
    db.add(m)
    db.flush()
    db.add(AuditEventORM(actor=role.value, action="models.register", object_id=m.id, details={"name": m.name, "version": m.version}))
    db.commit()
    return {"model_id": m.id, "name": m.name, "version": m.version, "artifact_hash": m.artifact_hash}


@router.get("")
def list_models(
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.scalars(select(ModelVersionORM)).all()
    return {
        "items": [
            {
                "model_id": r.id,
                "name": r.name,
                "version": r.version,
                "artifact_hash": r.artifact_hash,
                "config": r.config,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }

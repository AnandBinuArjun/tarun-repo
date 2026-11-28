"""Append-only blinded human verification review routes."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.schemas import ReviewDecision, Severity
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM, FindingORM, ReviewORM

router = APIRouter(prefix="/findings", tags=["reviews"])


class CreateReviewRequest(BaseModel):
    reviewer_pseudonym: str = Field(min_length=1, max_length=128)
    decision: ReviewDecision
    rationale: str = Field(min_length=3, max_length=4096)
    evidence_ids: list[UUID] = Field(default_factory=list)
    active_seconds: float = Field(ge=0.0)
    location_corrected: str | None = Field(default=None, max_length=512)
    cwe_corrected: str | None = Field(default=None, max_length=32)
    severity_corrected: Severity | None = None


@router.post("/{finding_id}/reviews", status_code=status.HTTP_201_CREATED)
def create_review(
    finding_id: str,
    body: CreateReviewRequest,
    role: Role = Depends(require_roles(Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    finding = db.get(FindingORM, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")

    rev = ReviewORM(
        finding_id=finding_id,
        reviewer=body.reviewer_pseudonym,
        decision=body.decision.value,
        rationale=body.rationale,
        evidence_ids=[str(e) for e in body.evidence_ids],
        active_seconds=body.active_seconds,
        location_corrected=body.location_corrected,
        cwe_corrected=body.cwe_corrected,
        severity_corrected=body.severity_corrected.value if body.severity_corrected else None,
    )
    db.add(rev)
    db.flush()
    db.add(
        AuditEventORM(
            actor=role.value,
            action="reviews.create",
            object_id=rev.id,
            details={"finding_id": finding_id, "decision": body.decision.value},
        )
    )
    db.commit()
    return {"review_id": rev.id, "finding_id": finding_id, "decision": rev.decision}


@router.get("/{finding_id}/reviews")
def list_reviews(
    finding_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.REVIEWER, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.scalars(select(ReviewORM).where(ReviewORM.finding_id == finding_id)).all()
    return {
        "items": [
            {
                "review_id": r.id,
                "finding_id": r.finding_id,
                "reviewer": r.reviewer,
                "decision": r.decision,
                "rationale": r.rationale,
                "active_seconds": r.active_seconds,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }

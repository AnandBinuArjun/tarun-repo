"""Timed manual penetration testing workflow routes (assessor sessions, timer, findings, locking, export)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.schemas import Severity, build_canonical_key
from backend.auth import Role, require_roles
from backend.db import get_db
from backend.models import AuditEventORM, EvidenceLinkORM, ExperimentORM, FindingORM, ObservationORM, RunORM

router = APIRouter(prefix="/manual", tags=["manual"])


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_iso(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


class CreateManualSessionRequest(BaseModel):
    experiment_id: str = Field(min_length=1, max_length=36)
    assessor_pseudonym: str = Field(min_length=2, max_length=128)
    experience_level: str = Field(min_length=2, max_length=64)
    dataset_version_id: str = Field(min_length=1, max_length=36)
    snapshot_id: str = Field(min_length=1, max_length=128)


class FinishManualSessionRequest(BaseModel):
    evidence_acquisition_seconds: float = Field(ge=0.0, default=0.0)
    finding_analysis_seconds: float = Field(ge=0.0, default=0.0)
    reporting_seconds: float = Field(ge=0.0, default=0.0)


class ManualFindingSubmitItem(BaseModel):
    target_alias: str = Field(default="bloghub-lab-01", pattern=r"^bloghub-lab-01$")
    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=256)
    cwe: str = Field(pattern=r"^CWE-\d+$")
    cve: str | None = Field(default=None, pattern=r"^CVE-\d{4}-\d{4,}$")
    severity: Severity
    rationale: str = Field(min_length=5, max_length=4000)
    evidence_ids: list[str] = Field(min_length=1)


class SubmitManualFindingsRequest(BaseModel):
    findings: list[ManualFindingSubmitItem] = Field(min_length=1)


def _get_manual_run(db: Session, session_id: str) -> RunORM:
    run = db.get(RunORM, session_id)
    if run is None or run.method != "manual_baseline":
        raise HTTPException(status_code=404, detail="Manual assessment session not found")
    return run


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
def create_manual_session(
    body: CreateManualSessionRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exp = db.get(ExperimentORM, body.experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="Experiment not found")

    timing = {
        "assessor_pseudonym": body.assessor_pseudonym,
        "experience_level": body.experience_level,
        "dataset_version_id": body.dataset_version_id,
        "snapshot_id": body.snapshot_id,
        "start_timestamp": None,
        "end_timestamp": None,
        "last_resumed_at": None,
        "last_paused_at": None,
        "active_seconds": 0.0,
        "paused_seconds": 0.0,
        "total_elapsed_seconds": 0.0,
        "evidence_acquisition_seconds": 0.0,
        "finding_analysis_seconds": 0.0,
        "reporting_seconds": 0.0,
        "locked": False,
        "submission_sha256": None,
    }
    run = RunORM(
        experiment_id=body.experiment_id,
        model_id=None,
        method="manual_baseline",
        seed=None,
        status="registered",
        timing=timing,
    )
    db.add(run)
    db.flush()
    db.add(
        AuditEventORM(
            actor=role.value,
            action="manual.session_created",
            object_id=run.id,
            details={"assessor_pseudonym": body.assessor_pseudonym, "snapshot_id": body.snapshot_id},
        )
    )
    db.commit()
    return {"session_id": run.id, "status": run.status, "timing": run.timing}


@router.post("/sessions/{session_id}/start")
def start_manual_session(
    session_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        raise HTTPException(status_code=409, detail="Manual baseline session is locked")
    if run.status not in {"registered"}:
        raise HTTPException(status_code=409, detail=f"Cannot start session in status '{run.status}'")
    now = _utcnow_iso()
    timing["start_timestamp"] = now
    timing["last_resumed_at"] = now
    run.status = "running"
    run.timing = timing
    db.add(AuditEventORM(actor=role.value, action="manual.timer_started", object_id=run.id, details={"timestamp": now}))
    db.commit()
    return {"session_id": run.id, "status": run.status, "timing": run.timing}


@router.post("/sessions/{session_id}/pause")
def pause_manual_session(
    session_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        raise HTTPException(status_code=409, detail="Manual baseline session is locked")
    if run.status != "running":
        raise HTTPException(status_code=409, detail=f"Cannot pause session in status '{run.status}'")
    now_dt = datetime.now(timezone.utc)
    resumed_dt = _parse_iso(timing["last_resumed_at"])
    timing["active_seconds"] = round(float(timing.get("active_seconds", 0.0)) + max(0.0, (now_dt - resumed_dt).total_seconds()), 4)
    timing["last_paused_at"] = now_dt.isoformat()
    run.status = "paused"
    run.timing = timing
    db.add(AuditEventORM(actor=role.value, action="manual.timer_paused", object_id=run.id, details={"active_seconds": timing["active_seconds"]}))
    db.commit()
    return {"session_id": run.id, "status": run.status, "timing": run.timing}


@router.post("/sessions/{session_id}/resume")
def resume_manual_session(
    session_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        raise HTTPException(status_code=409, detail="Manual baseline session is locked")
    if run.status != "paused":
        raise HTTPException(status_code=409, detail=f"Cannot resume session in status '{run.status}'")
    now_dt = datetime.now(timezone.utc)
    paused_dt = _parse_iso(timing["last_paused_at"])
    timing["paused_seconds"] = round(float(timing.get("paused_seconds", 0.0)) + max(0.0, (now_dt - paused_dt).total_seconds()), 4)
    timing["last_resumed_at"] = now_dt.isoformat()
    run.status = "running"
    run.timing = timing
    db.add(AuditEventORM(actor=role.value, action="manual.timer_resumed", object_id=run.id, details={"paused_seconds": timing["paused_seconds"]}))
    db.commit()
    return {"session_id": run.id, "status": run.status, "timing": run.timing}


@router.post("/sessions/{session_id}/finish")
def finish_manual_session(
    session_id: str,
    body: FinishManualSessionRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        raise HTTPException(status_code=409, detail="Manual baseline session is locked")
    if run.status not in {"running", "paused"}:
        raise HTTPException(status_code=409, detail=f"Cannot finish session in status '{run.status}'")
    now_dt = datetime.now(timezone.utc)
    if run.status == "running" and timing.get("last_resumed_at"):
        resumed_dt = _parse_iso(timing["last_resumed_at"])
        timing["active_seconds"] = round(float(timing.get("active_seconds", 0.0)) + max(0.0, (now_dt - resumed_dt).total_seconds()), 4)
    elif run.status == "paused" and timing.get("last_paused_at"):
        paused_dt = _parse_iso(timing["last_paused_at"])
        timing["paused_seconds"] = round(float(timing.get("paused_seconds", 0.0)) + max(0.0, (now_dt - paused_dt).total_seconds()), 4)

    start_dt = _parse_iso(timing["start_timestamp"])
    timing["end_timestamp"] = now_dt.isoformat()
    timing["total_elapsed_seconds"] = round(max(0.0, (now_dt - start_dt).total_seconds()), 4)
    timing["evidence_acquisition_seconds"] = body.evidence_acquisition_seconds
    timing["finding_analysis_seconds"] = body.finding_analysis_seconds
    timing["reporting_seconds"] = body.reporting_seconds
    run.status = "finished"
    run.finished_at = now_dt
    run.timing = timing
    db.add(AuditEventORM(actor=role.value, action="manual.timer_finished", object_id=run.id, details={"total_elapsed_seconds": timing["total_elapsed_seconds"]}))
    db.commit()
    return {"session_id": run.id, "status": run.status, "timing": run.timing}


@router.post("/sessions/{session_id}/findings", status_code=status.HTTP_201_CREATED)
def submit_manual_findings(
    session_id: str,
    body: SubmitManualFindingsRequest,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        raise HTTPException(status_code=409, detail="Manual baseline session is locked; cannot modify findings")

    created_ids: list[str] = []
    for item in body.findings:
        for obs_id in item.evidence_ids:
            if db.get(ObservationORM, obs_id) is None:
                raise HTTPException(status_code=422, detail=f"Unknown evidence observation_id '{obs_id}'")
        snapshot_id = str(timing.get("snapshot_id") or "snap-01")
        ckey = build_canonical_key(item.target_alias, snapshot_id, item.component, item.location, item.cwe)
        f_row = FindingORM(
            run_id=run.id,
            canonical_key=ckey,
            cwe=item.cwe,
            cve=item.cve,
            severity=item.severity.value,
            confidence=None,
            rationale=item.rationale,
            abstained=False,
        )
        db.add(f_row)
        db.flush()
        for obs_id in dict.fromkeys(item.evidence_ids):
            db.add(EvidenceLinkORM(finding_id=f_row.id, observation_id=obs_id))
        created_ids.append(f_row.id)

    db.add(AuditEventORM(actor=role.value, action="manual.findings_submitted", object_id=run.id, details={"count": len(created_ids)}))
    db.commit()
    return {"session_id": run.id, "finding_ids": created_ids, "count": len(created_ids)}


@router.post("/sessions/{session_id}/lock")
def lock_manual_session(
    session_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    timing = dict(run.timing or {})
    if timing.get("locked"):
        return {"session_id": run.id, "status": run.status, "submission_sha256": timing.get("submission_sha256")}

    findings = db.scalars(select(FindingORM).where(FindingORM.run_id == run.id).order_by(FindingORM.canonical_key)).all()
    payload = {
        "session_id": run.id,
        "experiment_id": run.experiment_id,
        "assessor_pseudonym": timing.get("assessor_pseudonym"),
        "experience_level": timing.get("experience_level"),
        "dataset_version_id": timing.get("dataset_version_id"),
        "snapshot_id": timing.get("snapshot_id"),
        "findings": [
            {
                "canonical_key": f.canonical_key,
                "cwe": f.cwe,
                "severity": f.severity,
                "rationale": f.rationale,
            }
            for f in findings
        ],
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    timing["locked"] = True
    timing["submission_sha256"] = digest
    run.status = "locked"
    run.timing = timing
    db.add(AuditEventORM(actor=role.value, action="manual.baseline_locked", object_id=run.id, details={"submission_sha256": digest}))
    db.commit()
    return {"session_id": run.id, "status": run.status, "submission_sha256": digest}


@router.get("/sessions/{session_id}/export")
def export_manual_session(
    session_id: str,
    role: Role = Depends(require_roles(Role.ANALYST, Role.EVALUATOR)),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    run = _get_manual_run(db, session_id)
    findings = db.scalars(select(FindingORM).where(FindingORM.run_id == run.id).order_by(FindingORM.canonical_key)).all()
    exported_findings = []
    for f in findings:
        ev_rows = db.scalars(select(EvidenceLinkORM.observation_id).where(EvidenceLinkORM.finding_id == f.id)).all()
        exported_findings.append(
            {
                "finding_id": f.id,
                "canonical_key": f.canonical_key,
                "cwe": f.cwe,
                "cve": f.cve,
                "severity": f.severity,
                "rationale": f.rationale,
                "evidence_ids": list(ev_rows),
            }
        )
    return {
        "session_id": run.id,
        "experiment_id": run.experiment_id,
        "status": run.status,
        "timing": run.timing,
        "findings": exported_findings,
    }

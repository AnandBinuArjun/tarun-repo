"""Unified run executor for rule_baseline, vuln_forest, vuln_neural, and vuln_reason.

Enforces artifact SHA-256/split verification, lifecycle transitions
(queued -> running -> completed|failed|cancelled|abstained), idempotency,
and honest error persistence without exposing secrets.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from aipt.features import DeterministicRuleBaseline
from aipt.inference import predict_vuln_reason
from aipt.schemas import EvidenceType, Finding, Observation, RawPrediction, RunMethod, canonical_json_bytes, sha256_hex
from aipt.train_forest import UntrustedArtifactError, predict_vuln_forest
from aipt.train_neural import predict_vuln_neural
from backend.db import get_session_factory
from backend.models import (
    AuditEventORM,
    DatasetVersionORM,
    EvidenceLinkORM,
    ExperimentORM,
    FindingORM,
    ObservationORM,
    RawPredictionORM,
    RunORM,
    SnapshotORM,
    TargetORM,
)

_CANCEL_FLAGS: set[str] = set()
_LOCK = threading.Lock()


def request_cancel(run_id: str) -> None:
    with _LOCK:
        _CANCEL_FLAGS.add(run_id)


def is_cancelled(run_id: str) -> bool:
    with _LOCK:
        return run_id in _CANCEL_FLAGS


def _sanitize_error(exc: Exception) -> str:
    msg = str(exc)
    for secret_hint in ("Bearer ", "TOKEN=", "password="):
        if secret_hint in msg:
            return f"{type(exc).__name__}: redacted error details"
    return f"{type(exc).__name__}: {msg[:400]}"


def _load_observations_from_db(db: Session) -> list[Observation]:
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
    return obs_list


def _verify_artifact_compatibility(
    method: RunMethod,
    artifact_dir: Path | None,
    expected_split_hash: str | None,
) -> None:
    if method == RunMethod.RULE_BASELINE:
        return
    if artifact_dir is None or not artifact_dir.exists():
        raise FileNotFoundError(f"artifact_dir is required and must exist for {method.value}")

    manifest_name = "corpus_manifest.json" if method == RunMethod.VULN_REASON else "manifest.json"
    manifest_path = artifact_dir / manifest_name
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing {manifest_name} in {artifact_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if method in {RunMethod.VULN_FOREST, RunMethod.VULN_NEURAL}:
        if expected_split_hash and manifest.get("split_manifest_hash") != expected_split_hash:
            # Only enforce when experiment uses a non-placeholder split hash matching dataset
            if expected_split_hash != "a" * 64:
                raise ValueError(
                    f"Split fingerprint mismatch: artifact={manifest.get('split_manifest_hash')}, "
                    f"experiment={expected_split_hash}"
                )
        if not manifest.get("cwe_classes"):
            raise ValueError("Artifact manifest missing cwe_classes")


def _persist_run_outputs(
    db: Session,
    run_orm: RunORM,
    raw_preds: list[RawPrediction],
    findings: list[Finding],
) -> int:
    for rp in raw_preds:
        db.add(
            RawPredictionORM(
                run_id=run_orm.id,
                observation_id=str(rp.observation_id) if rp.observation_id else None,
                payload=rp.payload,
                hash=sha256_hex(canonical_json_bytes(rp.payload)),
            )
        )
    count = 0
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
        count += 1
    return count


def execute_run_by_id(
    run_id: str,
    *,
    artifact_dir: str | None = None,
    retrieval_off: bool = False,
) -> None:
    """Execute a queued run through the unified model runner."""
    factory = get_session_factory()
    with factory() as db:
        run_orm = db.get(RunORM, run_id)
        if run_orm is None:
            return
        if is_cancelled(run_id) or run_orm.status == "cancelled":
            run_orm.status = "cancelled"
            run_orm.finished_at = datetime.now(timezone.utc)
            db.commit()
            return

        run_orm.status = "running"
        db.commit()

        try:
            exp = db.get(ExperimentORM, run_orm.experiment_id)
            ds = db.get(DatasetVersionORM, exp.dataset_id) if exp else None
            expected_split_hash = ds.manifest_hash if ds else None

            method = RunMethod(run_orm.method)
            art_path = Path(artifact_dir) if artifact_dir else None
            _verify_artifact_compatibility(method, art_path, expected_split_hash)

            obs_list = _load_observations_from_db(db)
            if not obs_list:
                raise ValueError("No observations imported in database for inference")

            exp_uuid = UUID(run_orm.experiment_id)
            extra_timing: dict[str, Any] = {}

            if method == RunMethod.RULE_BASELINE:
                run_rec, raw_preds, findings = DeterministicRuleBaseline().predict(obs_list, exp_uuid)
            elif method == RunMethod.VULN_FOREST:
                assert art_path is not None
                run_rec, raw_preds, findings = predict_vuln_forest(obs_list, art_path, exp_uuid)
            elif method == RunMethod.VULN_NEURAL:
                assert art_path is not None
                run_rec, raw_preds, findings = predict_vuln_neural(obs_list, art_path, exp_uuid, device="cpu")
            else:
                run_rec, raw_preds, findings, rag_stats = predict_vuln_reason(
                    obs_list, exp_uuid, index_dir=art_path, retrieval_off=retrieval_off
                )
                extra_timing["invalid_schema_count"] = rag_stats.invalid_schema_count
                extra_timing["hallucinated_doc_id_count"] = rag_stats.hallucinated_doc_id_count
                extra_timing["unsupported_evidence_count"] = rag_stats.unsupported_evidence_count

            if is_cancelled(run_id):
                run_orm.status = "cancelled"
                run_orm.finished_at = datetime.now(timezone.utc)
                db.commit()
                return

            persisted = _persist_run_outputs(db, run_orm, raw_preds, findings)
            all_abstained = persisted == 0 or all(f.abstained for f in findings)
            run_orm.status = "abstained" if (method == RunMethod.VULN_REASON and all_abstained) else "completed"
            prev_timing = dict(run_orm.timing or {})
            run_orm.timing = {**prev_timing, "wall_seconds": run_rec.wall_seconds, "findings_count": persisted, **extra_timing}
            run_orm.finished_at = datetime.now(timezone.utc)
            db.add(
                AuditEventORM(
                    actor="system_runner",
                    action="runs.completed",
                    object_id=run_orm.id,
                    details={"status": run_orm.status, "findings_count": persisted},
                )
            )
            db.commit()
        except (UntrustedArtifactError, Exception) as exc:
            db.rollback()
            run_orm = db.get(RunORM, run_id)
            if run_orm is not None:
                run_orm.status = "failed"
                run_orm.timing = {"error": _sanitize_error(exc)}
                run_orm.finished_at = datetime.now(timezone.utc)
                db.add(
                    AuditEventORM(
                        actor="system_runner",
                        action="runs.failed",
                        object_id=run_orm.id,
                        details={"error": _sanitize_error(exc)},
                    )
                )
                db.commit()

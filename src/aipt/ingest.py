"""Safe observation, label, ground truth, and manual baseline ingestion.

Enforces bounded file sizes, SHA-256 integrity, secret-pattern rejection,
content-hash deduplication, and near-duplicate detection.
All imported evidence is treated as untrusted data.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from aipt.schemas import (
    Finding,
    GroundTruthRecord,
    LabelRecord,
    ManualBaselineSubmission,
    Observation,
    RawPrediction,
    RunMethod,
    RunRecord,
    RunStatus,
    Severity,
    canonical_json_bytes,
    deduplicate_findings,
    sha256_hex,
    utc_now,
)

DEFAULT_MAX_IMPORT_BYTES = 5 * 1024 * 1024  # 5 MiB

# Patterns that indicate unsanitised secrets/credentials that must be rejected before ingestion.
UNSANITISED_SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    re.compile(r"(?i)aws_secret_access_key\s*[:=]\s*[A-Za-z0-9/+=]{30,}"),
    re.compile(r"(?i)ghp_[A-Za-z0-9]{30,}"),
]


class IngestionError(ValueError):
    """Raised when an import batch fails validation, size, or security checks."""


def normalize_for_near_dup(text: str) -> str:
    """Normalize text for near-duplicate detection (lowercase, collapsed whitespace)."""
    return re.sub(r"\s+", " ", text.strip().lower())


def token_jaccard(a: str, b: str) -> float:
    """Compute token-level Jaccard similarity between two normalized strings."""
    ta = set(a.split())
    tb = set(b.split())
    if not ta and not tb:
        return 1.0
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _check_safe_path(path: Path, allowed_root: Path | None = None) -> Path:
    resolved = path.resolve()
    if allowed_root is not None:
        root_resolved = allowed_root.resolve()
        try:
            resolved.relative_to(root_resolved)
        except ValueError as exc:
            raise IngestionError(f"Path traversal blocked: {path} is outside {allowed_root}") from exc
    if not resolved.exists() or not resolved.is_file():
        raise IngestionError(f"Input file does not exist: {path}")
    return resolved


def _read_bounded_json(path: Path, max_bytes: int = DEFAULT_MAX_IMPORT_BYTES, allowed_root: Path | None = None) -> Any:
    resolved = _check_safe_path(path, allowed_root=allowed_root)
    size = resolved.stat().st_size
    if size > max_bytes:
        raise IngestionError(f"Import file exceeds maximum size ({size} > {max_bytes} bytes)")
    try:
        return json.loads(resolved.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise IngestionError(f"Malformed JSON in {path.name}: {exc}") from exc


def contains_unsanitised_secret(text: str) -> bool:
    """Return True if text contains high-confidence unsanitised secret material."""
    return any(pat.search(text) for pat in UNSANITISED_SECRET_PATTERNS)


@dataclass
class ObservationImportResult:
    accepted: list[Observation]
    rejected: list[dict[str, Any]]
    duplicates_skipped: int
    near_duplicates_flagged: list[str]
    batch_sha256: str


def import_observations(
    source_path: Path,
    *,
    max_bytes: int = DEFAULT_MAX_IMPORT_BYTES,
    allowed_root: Path | None = None,
    near_dup_threshold: float = 0.92,
    bloghub_only: bool = False,
) -> ObservationImportResult:
    """Load, validate, verify SHA-256, check secrets, and deduplicate observations."""
    from aipt.safety import LabScopePolicy

    policy = LabScopePolicy() if bloghub_only else None
    raw = _read_bounded_json(source_path, max_bytes=max_bytes, allowed_root=allowed_root)
    items = raw.get("observations") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise IngestionError("Expected a JSON list or {'observations': [...]} object")

    accepted: list[Observation] = []
    rejected: list[dict[str, Any]] = []
    seen_hashes: set[str] = set()
    seen_ids: set[UUID] = set()
    accepted_norm_texts: list[tuple[UUID, str]] = []
    duplicates_skipped = 0
    near_duplicates_flagged: list[str] = []

    for idx, item in enumerate(items):
        try:
            obs = Observation.model_validate(item)
        except Exception as exc:
            rejected.append({"index": idx, "reason": f"schema_validation_error: {exc}"})
            continue

        if policy is not None:
            try:
                policy.check_target_alias(obs.target_alias, allow_synthetic=obs.is_synthetic)
            except Exception as exc:
                rejected.append({"index": idx, "observation_id": str(obs.observation_id), "reason": f"scope_violation: {exc}"})
                continue

        if not obs.verify_sha256():
            rejected.append({"index": idx, "observation_id": str(obs.observation_id), "reason": "sha256_mismatch"})
            continue

        if contains_unsanitised_secret(obs.sanitised_text):
            rejected.append(
                {"index": idx, "observation_id": str(obs.observation_id), "reason": "unsanitised_secret_detected"}
            )
            continue

        if obs.sha256 in seen_hashes or obs.observation_id in seen_ids:
            duplicates_skipped += 1
            continue

        norm_text = normalize_for_near_dup(obs.sanitised_text)
        for prev_id, prev_norm in accepted_norm_texts:
            if token_jaccard(norm_text, prev_norm) >= near_dup_threshold:
                near_duplicates_flagged.append(f"{obs.observation_id}~{prev_id}")
                break

        seen_hashes.add(obs.sha256)
        seen_ids.add(obs.observation_id)
        accepted_norm_texts.append((obs.observation_id, norm_text))
        accepted.append(obs)

    if any(o.is_synthetic for o in accepted) and any(not o.is_synthetic for o in accepted):
        raise IngestionError("Mixed synthetic and real observations in the same batch are forbidden")

    batch_sha256 = sha256_hex(canonical_json_bytes([o.model_dump(mode="json") for o in accepted]))
    return ObservationImportResult(
        accepted=accepted,
        rejected=rejected,
        duplicates_skipped=duplicates_skipped,
        near_duplicates_flagged=near_duplicates_flagged,
        batch_sha256=batch_sha256,
    )


def import_labels(
    source_path: Path,
    valid_observation_ids: set[UUID],
    *,
    max_bytes: int = DEFAULT_MAX_IMPORT_BYTES,
    allowed_root: Path | None = None,
) -> tuple[list[LabelRecord], list[dict[str, Any]]]:
    """Import tri-state observation labels (present / absent / unknown)."""
    raw = _read_bounded_json(source_path, max_bytes=max_bytes, allowed_root=allowed_root)
    items = raw.get("labels") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise IngestionError("Expected a JSON list or {'labels': [...]} object")

    accepted: list[LabelRecord] = []
    rejected: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        try:
            lbl = LabelRecord.model_validate(item)
        except Exception as exc:
            rejected.append({"index": idx, "reason": f"schema_validation_error: {exc}"})
            continue
        if lbl.observation_id not in valid_observation_ids:
            rejected.append(
                {
                    "index": idx,
                    "observation_id": str(lbl.observation_id),
                    "reason": "unknown_observation_id",
                }
            )
            continue
        accepted.append(lbl)
    return accepted, rejected


def import_ground_truth(
    source_path: Path,
    *,
    max_bytes: int = DEFAULT_MAX_IMPORT_BYTES,
    allowed_root: Path | None = None,
) -> list[GroundTruthRecord]:
    """Import independent ground-truth records into restricted truth representation."""
    raw = _read_bounded_json(source_path, max_bytes=max_bytes, allowed_root=allowed_root)
    items = raw.get("ground_truth") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise IngestionError("Expected a JSON list or {'ground_truth': [...]} object")
    return [GroundTruthRecord.model_validate(item) for item in items]


def ingest_manual_baseline(
    submission_path: Path,
    experiment_id: UUID,
    valid_observation_ids: set[UUID],
    *,
    max_bytes: int = DEFAULT_MAX_IMPORT_BYTES,
    allowed_root: Path | None = None,
) -> tuple[ManualBaselineSubmission, RunRecord, list[RawPrediction], list[Finding]]:
    """Validate and lock a manual baseline submission, producing canonical Findings."""
    raw = _read_bounded_json(submission_path, max_bytes=max_bytes, allowed_root=allowed_root)
    sub = ManualBaselineSubmission.model_validate(raw)
    if not sub.locked:
        raise IngestionError("Manual baseline submission must be locked before ingestion")

    for mf in sub.findings:
        missing = [str(eid) for eid in mf.evidence_ids if eid not in valid_observation_ids]
        if missing:
            raise IngestionError(f"Manual finding references unknown observation_ids: {missing}")

    run_id = uuid4()
    now = utc_now()
    run = RunRecord(
        run_id=run_id,
        experiment_id=experiment_id,
        method=RunMethod.MANUAL,
        model_version=f"manual:{sub.assessor_id}:{sub.expertise_level}",
        seed=None,
        status=RunStatus.COMPLETED,
        wall_seconds=sub.elapsed_seconds,
        started_at=sub.submitted_at,
        finished_at=now,
    )

    raw_preds: list[RawPrediction] = [
        RawPrediction(
            run_id=run_id,
            observation_id=None,
            payload=sub.model_dump(mode="json"),
        )
    ]

    findings: list[Finding] = []
    for mf in sub.findings:
        findings.append(
            Finding(
                run_id=run_id,
                target_alias=sub.target_alias,
                snapshot_id=sub.snapshot_id,
                component=mf.component,
                location=mf.location,
                cwe=mf.cwe,
                cve=mf.cve,
                severity=mf.severity,
                confidence=None,
                evidence_ids=mf.evidence_ids,
                rationale=mf.rationale,
                abstained=False,
                model_version=run.model_version,
            )
        )

    return sub, run, raw_preds, deduplicate_findings(findings)

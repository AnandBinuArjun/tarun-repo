"""Unit tests for Phase 1 shared schemas, canonical identity, hashing and fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from aipt.schemas import (
    EvidenceType,
    Finding,
    GroundTruthRecord,
    LabelRecord,
    LabelState,
    ManualBaselineSubmission,
    ManualFindingInput,
    Observation,
    RAGResponseSchema,
    RawPrediction,
    ReviewDecision,
    ReviewRecord,
    Severity,
    SplitManifest,
    SplitName,
    build_canonical_key,
    deduplicate_findings,
)

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_observation_sha256_verification() -> None:
    digest = Observation.compute_content_sha256(
        target_alias="dvwa-01",
        snapshot_id="snap-1",
        family_id="fam-dvwa",
        evidence_type=EvidenceType.SOURCE_SNIPPET,
        sanitised_text="SELECT * FROM users WHERE id=$id",
        structured_features={"lang": "php"},
        source="export",
    )
    obs = Observation(
        target_alias="dvwa-01",
        snapshot_id="snap-1",
        family_id="fam-dvwa",
        evidence_type=EvidenceType.SOURCE_SNIPPET,
        sanitised_text="SELECT * FROM users WHERE id=$id",
        structured_features={"lang": "php"},
        source="export",
        sha256=digest,
        is_synthetic=True,
    )
    assert obs.verify_sha256() is True
    assert obs.collection_time.tzinfo is not None

    tampered = obs.model_copy(update={"sanitised_text": "tampered"})
    assert tampered.verify_sha256() is False


def test_unknown_label_is_distinct_from_absent() -> None:
    obs_id = uuid4()
    lbl_absent = LabelRecord(
        observation_id=obs_id,
        vulnerability_class="cwe-89",
        present=LabelState.ABSENT,
        independent_verifier="verifier-a",
        verification_evidence="Prepared statement verified",
    )
    lbl_unknown = LabelRecord(
        observation_id=obs_id,
        vulnerability_class="CWE-89",
        present=LabelState.UNKNOWN,
        independent_verifier="verifier-a",
        verification_evidence="Insufficient evidence",
    )
    assert lbl_absent.vulnerability_class == "CWE-89"
    assert lbl_absent.present != lbl_unknown.present
    assert lbl_unknown.present == LabelState.UNKNOWN


def test_canonical_key_and_deduplication() -> None:
    run_id = uuid4()
    ev1, ev2 = uuid4(), uuid4()
    f1 = Finding(
        run_id=run_id,
        target_alias="DVWA-01",
        snapshot_id="snap-1",
        component="SQLi ",
        location="/login.php",
        cwe="cwe-89",
        severity=Severity.HIGH,
        confidence=0.65,
        evidence_ids=[ev1],
        rationale="Concatenated query",
        abstained=False,
        model_version="VulnForest-1.0.0",
    )
    f2 = Finding(
        run_id=run_id,
        target_alias="dvwa-01",
        snapshot_id="snap-1",
        component="sqli",
        location="/login.php",
        cwe="CWE-89",
        severity=Severity.HIGH,
        confidence=0.82,
        evidence_ids=[ev2],
        rationale="Second observation for same canonical vulnerability",
        abstained=False,
        model_version="VulnForest-1.0.0",
    )
    f_abstained = Finding(
        run_id=run_id,
        target_alias="dvwa-01",
        snapshot_id="snap-1",
        component="other",
        location="/other.php",
        cwe="CWE-79",
        evidence_ids=[],
        rationale="Insufficient evidence",
        abstained=True,
        model_version="VulnForest-1.0.0",
    )
    assert f1.canonical_key == f2.canonical_key
    assert f1.canonical_key == build_canonical_key("dvwa-01", "snap-1", "sqli", "/login.php", "CWE-89")

    deduped = deduplicate_findings([f1, f2, f_abstained])
    assert len(deduped) == 1
    assert deduped[0].evidence_ids == [ev1, ev2]
    assert deduped[0].confidence == 0.82


def test_non_abstained_finding_requires_evidence() -> None:
    with pytest.raises(ValidationError):
        Finding(
            run_id=uuid4(),
            target_alias="dvwa-01",
            snapshot_id="snap-1",
            component="sqli",
            location="/login.php",
            cwe="CWE-89",
            evidence_ids=[],
            rationale="Missing evidence",
            abstained=False,
            model_version="VulnForest-1.0.0",
        )


def test_invalid_cwe_rejected() -> None:
    with pytest.raises(ValidationError):
        LabelRecord(
            observation_id=uuid4(),
            vulnerability_class="SQLi",
            present=LabelState.PRESENT,
            independent_verifier="v",
            verification_evidence="e",
        )


def test_split_manifest_rejects_group_leakage() -> None:
    with pytest.raises(ValidationError):
        SplitManifest(
            manifest_hash="a" * 64,
            seed=42,
            train_groups=["fam-a", "fam-b"],
            validation_groups=["fam-b"],
            test_groups=["fam-c"],
            observation_splits={str(uuid4()): SplitName.TRAIN},
        )


def test_rag_response_schema_abstention_rules() -> None:
    abstained_ok = RAGResponseSchema(
        abstained=True,
        insufficient_evidence_reason="Truncated log",
        findings=[],
    )
    assert abstained_ok.abstained is True

    with pytest.raises(ValidationError):
        RAGResponseSchema(abstained=False, findings=[])

    with pytest.raises(ValidationError):
        RAGResponseSchema(
            abstained=True,
            findings=[
                {
                    "component": "c",
                    "location": "/x",
                    "cwe": "CWE-79",
                    "evidence_ids": [str(uuid4())],
                    "rationale": "Contradicts abstained=True",
                }
            ],
        )


def test_raw_prediction_and_review_and_manual_submission() -> None:
    rp = RawPrediction(run_id=uuid4(), payload={"score": 0.9})
    assert len(rp.sha256) == 64

    rev = ReviewRecord(
        finding_id=uuid4(),
        reviewer_pseudonym="rev-01",
        decision=ReviewDecision.CONFIRMED,
        rationale="Verified against config",
        evidence_ids=[uuid4()],
        active_seconds=45.5,
    )
    assert rev.decision == ReviewDecision.CONFIRMED

    sub = ManualBaselineSubmission(
        target_alias="dvwa-01",
        snapshot_id="snap-1",
        assessor_id="assessor-01",
        expertise_level="senior",
        time_budget_seconds=1800,
        active_seconds=600,
        elapsed_seconds=620,
        findings=[
            ManualFindingInput(
                component="sqli",
                location="/sqli",
                cwe="CWE-89",
                evidence_ids=[uuid4()],
                rationale="Unsanitized query",
            )
        ],
    )
    assert sub.locked is True


def test_synthetic_fixtures_load_and_validate() -> None:
    obs_data = json.loads((FIXTURES_DIR / "synthetic_observations.json").read_text(encoding="utf-8"))
    lbl_data = json.loads((FIXTURES_DIR / "synthetic_labels.json").read_text(encoding="utf-8"))
    gt_data = json.loads((FIXTURES_DIR / "synthetic_ground_truth.json").read_text(encoding="utf-8"))

    observations = [Observation.model_validate(item) for item in obs_data["observations"]]
    labels = [LabelRecord.model_validate(item) for item in lbl_data["labels"]]
    truths = [GroundTruthRecord.model_validate(item) for item in gt_data["ground_truth"]]

    assert len(observations) >= 10
    assert all(o.is_synthetic for o in observations)
    assert all(o.verify_sha256() for o in observations)
    assert any(l.present == LabelState.UNKNOWN for l in labels)
    assert any(l.present == LabelState.ABSENT for l in labels)
    assert any(l.present == LabelState.PRESENT for l in labels)
    assert len(truths) == len(observations)

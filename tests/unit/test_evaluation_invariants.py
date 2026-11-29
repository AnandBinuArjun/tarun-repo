"""Phase 1 unit and invariant tests for Canonical Identity v2, adjudication, and evaluation."""

from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from aipt.diagnose import diagnose_canonical_mismatches
from aipt.evaluate import compute_rq2_additional_findings, evaluate_findings
from aipt.schemas import (
    AdjudicationState,
    CanonicalIdentityV2,
    Finding,
    GroundTruthRecord,
    Severity,
)


def _gt(target: str, snap: str, comp: str, loc: str, cwe: str, state: AdjudicationState, aliases: list[str] | None = None) -> GroundTruthRecord:
    return GroundTruthRecord(
        target_alias=target,
        snapshot_id=snap,
        component=comp,
        location=loc,
        cwe=cwe,
        state=state,
        location_aliases=aliases or [],
        verifier="independent_verifier",
    )


def _finding(target: str, snap: str, comp: str, loc: str, cwe: str, aliases: list[str] | None = None) -> Finding:
    return Finding(
        run_id=uuid4(),
        target_alias=target,
        snapshot_id=snap,
        component=comp,
        location=loc,
        cwe=cwe,
        severity=Severity.HIGH,
        confidence=0.8,
        evidence_ids=[uuid4()],
        location_aliases=aliases or [],
        rationale="Evidence-backed finding.",
        abstained=False,
        model_version="test-1.0.0",
    )


def test_canonical_identity_v2_normalization_and_unmapped_cwe() -> None:
    id1 = CanonicalIdentityV2(
        target_alias="DVWA-01",
        snapshot_id="snap-v1",
        component="SQLi Module",
        location="\\vulnerabilities\\sqli\\low.php/",
        vulnerability_family="cwe-89",
    )
    id2 = CanonicalIdentityV2(
        target_alias="dvwa-01",
        snapshot_id="snap-v1",
        component="sqli_module",
        location="/vulnerabilities/sqli/low.php",
        vulnerability_family="CWE-89",
    )
    assert id1.canonical_key == id2.canonical_key

    # Distinct snapshots or distinct vulnerabilities on same host must not collide
    id_snap2 = CanonicalIdentityV2(
        target_alias="dvwa-01",
        snapshot_id="snap-v2",
        component="sqli_module",
        location="/vulnerabilities/sqli/low.php",
        vulnerability_family="CWE-89",
    )
    id_cwe79 = CanonicalIdentityV2(
        target_alias="dvwa-01",
        snapshot_id="snap-v1",
        component="sqli_module",
        location="/vulnerabilities/sqli/low.php",
        vulnerability_family="CWE-79",
    )
    assert id1.canonical_key != id_snap2.canonical_key
    assert id1.canonical_key != id_cwe79.canonical_key

    with pytest.raises(ValidationError):
        CanonicalIdentityV2(
            target_alias="dvwa-01",
            snapshot_id="snap-v1",
            component="sqli_module",
            location="/low.php",
            vulnerability_family="UNMAPPED-XSS",
        )


def test_unmatched_prediction_is_pending_review_never_fp() -> None:
    gt = [
        _gt("t1", "s1", "auth", "/login", "CWE-89", AdjudicationState.CONFIRMED_PRESENT),
        _gt("t1", "s2", "auth", "/login", "CWE-89", AdjudicationState.CONFIRMED_ABSENT),
        _gt("t1", "s1", "logs", "/debug", "CWE-200", AdjudicationState.UNASSESSABLE),
    ]
    preds = [
        _finding("t1", "s1", "auth", "/login", "CWE-89"),  # TP
        _finding("t1", "s1", "logs", "/debug", "CWE-200"),  # unassessable, not FP
        _finding("t1", "s1", "novel", "/api/new", "CWE-79"),  # unmatched -> pending_review, NOT FP!
    ]
    summary = evaluate_findings(preds, gt, observation_count=2)
    assert summary.tp == 1
    assert summary.fp == 0
    assert summary.pending_review == 1
    assert summary.unassessable_matched == 1
    assert summary.precision == 1.0
    assert summary.candidate_precision_lower_bound == 0.5
    assert summary.coverage == 1.0
    assert summary.candidate_output_rate == 1.5  # 3 predictions / 2 observations


def test_evaluation_invariants_duplicates_cross_target_and_aliases() -> None:
    gt = [
        _gt("target-a", "s1", "search", "/search", "CWE-79", AdjudicationState.CONFIRMED_PRESENT, aliases=["/v1/search"]),
    ]
    # Duplicate predictions + alias match + cross-target prediction
    preds = [
        _finding("target-a", "s1", "search", "/v1/search", "CWE-79"),
        _finding("target-a", "s1", "search", "/search", "CWE-79"),
        _finding("target-b", "s1", "search", "/search", "CWE-79"),  # different target -> must NOT match target-a
    ]
    summary = evaluate_findings(preds, gt)
    assert summary.tp <= summary.confirmed_present_total
    assert summary.tp == 1
    assert summary.fp == 0
    assert summary.pending_review == 1  # target-b unmatched -> pending_review
    assert summary.coverage is not None and 0.0 <= summary.coverage <= 1.0


def test_rq2_candidate_verified_pending_and_false_novelty() -> None:
    gt = [
        _gt("t1", "s1", "a", "/a", "CWE-89", AdjudicationState.CONFIRMED_PRESENT),
        _gt("t1", "s1", "b", "/b", "CWE-79", AdjudicationState.CONFIRMED_PRESENT),
        _gt("t1", "s2", "c", "/c", "CWE-22", AdjudicationState.CONFIRMED_ABSENT),
    ]
    manual = [_finding("t1", "s1", "a", "/a", "CWE-89")]
    model = [
        _finding("t1", "s1", "a", "/a", "CWE-89"),
        _finding("t1", "s1", "b", "/b", "CWE-79"),  # verified additional
        _finding("t1", "s2", "c", "/c", "CWE-22"),  # false additional
        _finding("t1", "s1", "d", "/d", "CWE-798"),  # pending novelty
    ]
    rq2 = compute_rq2_additional_findings(model, manual, gt)
    assert rq2["candidate_novelty_count"] == 3
    assert rq2["verified_additional_count"] == 1
    assert rq2["false_additional_count"] == 1
    assert rq2["pending_novelty_count"] == 1
    assert rq2["additional_adjudicated_precision"] == 0.5


def test_diagnose_canonical_mismatches_reports_component_location_diffs() -> None:
    gt = [_gt("t1", "s1", "sqli_module", "/low.php", "CWE-89", AdjudicationState.CONFIRMED_PRESENT)]
    bad_pred = _finding("t1", "s1", "sanitised_export", "s1", "CWE-89")
    rep = diagnose_canonical_mismatches([bad_pred], gt)
    assert rep.exact_matches == 0
    assert rep.mismatch_counts["component"] == 1
    assert rep.mismatch_counts["location"] == 1

"""Evaluation engine for RQ1 (performance), RQ2 (additional findings), and RQ3 (limitations).

Adjudication semantics:
- confirmed_present (or legacy present) matched -> TP (1-to-1 per canonical identity)
- confirmed_absent (or legacy absent) matched -> FP
- pending_review / unmatched prediction -> pending_review (NEVER automatically FP)
- disputed -> disputed
- unassessable / unknown -> unassessable

Metrics:
- coverage = verified TP / total confirmed positives, strictly in [0, 1]
- candidate_output_rate = active predictions / observations (may exceed 1.0)
- precision = TP / (TP + FP) (adjudicated precision; null if TP+FP == 0)
- candidate_precision_lower_bound = TP / (TP + FP + pending_review)
- Undefined denominators always return None (null).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from aipt.schemas import (
    AdjudicationState,
    Finding,
    GroundTruthRecord,
    MetricRecord,
    ReviewDecision,
    ReviewRecord,
    build_canonical_key,
    coerce_adjudication_state,
)


def safe_div(num: int | float, den: int | float) -> float | None:
    """Return num / den or None if den == 0."""
    if den == 0:
        return None
    return round(float(num) / float(den), 6)


@dataclass
class EvaluationSummary:
    tp: int
    fp: int
    fn: int
    pending_review: int
    disputed: int
    unassessable_matched: int
    unknown_matched: int  # alias for unassessable_matched for backward compatibility
    abstentions: int
    total_candidates: int
    confirmed_present_total: int
    confirmed_absent_total: int
    precision: float | None
    candidate_precision_lower_bound: float | None
    recall: float | None
    f1: float | None
    false_discovery_rate: float | None
    coverage: float | None
    candidate_output_rate: float | None
    abstention_rate: float | None


def _finding_match_keys(f: Finding) -> list[str]:
    keys = [f.canonical_key]
    for alias in getattr(f, "location_aliases", []):
        keys.append(build_canonical_key(f.target_alias, f.snapshot_id, f.component, alias, f.cwe))
    return keys


def _truth_match_keys(gt: GroundTruthRecord) -> list[str]:
    keys = [gt.canonical_key]
    for alias in getattr(gt, "location_aliases", []):
        keys.append(build_canonical_key(gt.target_alias, gt.snapshot_id, gt.component, alias, gt.cwe))
    return keys


def evaluate_findings(
    findings: list[Finding],
    ground_truth: list[GroundTruthRecord],
    *,
    observation_count: int | None = None,
) -> EvaluationSummary:
    """Evaluate canonical findings against frozen ground truth with 1-to-1 matching.

    Unmatched predictions are classified as pending_review, NOT FP.
    """
    truth_by_key: dict[str, tuple[str, AdjudicationState]] = {}
    present_canonical: set[str] = set()
    absent_canonical: set[str] = set()

    for gt in ground_truth:
        st = coerce_adjudication_state(gt.state)
        if st == AdjudicationState.CONFIRMED_PRESENT:
            present_canonical.add(gt.canonical_key)
        elif st == AdjudicationState.CONFIRMED_ABSENT:
            absent_canonical.add(gt.canonical_key)
        for mk in _truth_match_keys(gt):
            truth_by_key[mk] = (gt.canonical_key, st)

    abstentions = sum(1 for f in findings if f.abstained)
    active = [f for f in findings if not f.abstained]

    matched_present: set[str] = set()
    matched_absent: set[str] = set()
    matched_disputed: set[str] = set()
    matched_unassessable: set[str] = set()
    pending_keys: set[str] = set()
    seen_pred_canonical: set[str] = set()

    for f in active:
        if f.canonical_key in seen_pred_canonical:
            continue
        seen_pred_canonical.add(f.canonical_key)

        matched: tuple[str, AdjudicationState] | None = None
        for mk in _finding_match_keys(f):
            if mk in truth_by_key:
                matched = truth_by_key[mk]
                break

        if matched is None:
            pending_keys.add(f.canonical_key)
            continue

        gt_canon, st = matched
        if st == AdjudicationState.CONFIRMED_PRESENT:
            matched_present.add(gt_canon)
        elif st == AdjudicationState.CONFIRMED_ABSENT:
            matched_absent.add(gt_canon)
        elif st == AdjudicationState.PENDING_REVIEW:
            pending_keys.add(gt_canon)
        elif st == AdjudicationState.DISPUTED:
            matched_disputed.add(gt_canon)
        else:
            matched_unassessable.add(gt_canon)

    tp = len(matched_present)
    fp = len(matched_absent)
    fn = len(present_canonical - matched_present)
    pending_review = len(pending_keys)
    disputed = len(matched_disputed)
    unassessable_matched = len(matched_unassessable)

    precision = safe_div(tp, tp + fp)
    candidate_precision_lb = safe_div(tp, tp + fp + pending_review)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * tp, (2 * tp) + fp + fn)
    fdr = safe_div(fp, tp + fp)
    # Ground-truth detection coverage in [0, 1]
    coverage = safe_div(tp, len(present_canonical))
    candidate_output_rate = safe_div(len(seen_pred_canonical), observation_count) if observation_count is not None else None
    abstention_rate = safe_div(abstentions, len(findings))

    return EvaluationSummary(
        tp=tp,
        fp=fp,
        fn=fn,
        pending_review=pending_review,
        disputed=disputed,
        unassessable_matched=unassessable_matched,
        unknown_matched=unassessable_matched,
        abstentions=abstentions,
        total_candidates=len(seen_pred_canonical),
        confirmed_present_total=len(present_canonical),
        confirmed_absent_total=len(absent_canonical),
        precision=precision,
        candidate_precision_lower_bound=candidate_precision_lb,
        recall=recall,
        f1=f1,
        false_discovery_rate=fdr,
        coverage=coverage,
        candidate_output_rate=candidate_output_rate,
        abstention_rate=abstention_rate,
    )


def compute_rq2_additional_findings(
    model_findings: list[Finding],
    manual_findings: list[Finding],
    ground_truth: list[GroundTruthRecord],
) -> dict[str, Any]:
    """Compute RQ2: candidate novelty, verified novelty, pending novelty, and false additional findings."""
    present_keys = {
        gt.canonical_key
        for gt in ground_truth
        if coerce_adjudication_state(gt.state) == AdjudicationState.CONFIRMED_PRESENT
    }
    absent_keys = {
        gt.canonical_key
        for gt in ground_truth
        if coerce_adjudication_state(gt.state) == AdjudicationState.CONFIRMED_ABSENT
    }
    unassessable_keys = {
        gt.canonical_key
        for gt in ground_truth
        if coerce_adjudication_state(gt.state) in {AdjudicationState.UNASSESSABLE, AdjudicationState.DISPUTED}
    }

    model_keys = {f.canonical_key for f in model_findings if not f.abstained}
    manual_keys = {f.canonical_key for f in manual_findings if not f.abstained}

    candidate_novelty = sorted(model_keys - manual_keys)
    cand_set = set(candidate_novelty)

    verified_model = model_keys & present_keys
    verified_manual = manual_keys & present_keys
    verified_additional = sorted(verified_model - verified_manual)
    missed_manual = sorted(verified_manual - verified_model)

    false_additional = sorted(cand_set & absent_keys)
    unknown_additional = sorted(cand_set & unassessable_keys)
    pending_novelty = sorted(cand_set - present_keys - absent_keys - unassessable_keys)

    return {
        "candidate_novelty_count": len(candidate_novelty),
        "candidate_novelty_keys": candidate_novelty,
        "verified_additional_count": len(verified_additional),
        "verified_additional_keys": verified_additional,
        "pending_novelty_count": len(pending_novelty),
        "pending_novelty_keys": pending_novelty,
        "false_additional_count": len(false_additional),
        "false_additional_keys": false_additional,
        "unknown_additional_count": len(unknown_additional),
        "missed_manual_count": len(missed_manual),
        "missed_manual_keys": missed_manual,
        "additional_candidate_count": len(candidate_novelty),
        "additional_adjudicated_precision": safe_div(
            len(verified_additional), len(verified_additional) + len(false_additional)
        ),
        "additional_candidate_precision": safe_div(len(verified_additional), len(candidate_novelty)),
    }


def compute_rq3_limitations(
    findings: list[Finding],
    reviews: list[ReviewRecord],
    *,
    invalid_schema_count: int = 0,
    unsupported_evidence_count: int = 0,
    hallucinated_id_count: int = 0,
    duplicate_count: int = 0,
) -> dict[str, Any]:
    """Compute RQ3: failure modes and human verification effort."""
    total_active_seconds = sum(r.active_seconds for r in reviews)
    corrections = sum(
        1
        for r in reviews
        if r.location_corrected is not None or r.cwe_corrected is not None or r.severity_corrected is not None
    )
    confirmed = sum(1 for r in reviews if r.decision == ReviewDecision.CONFIRMED)
    rejected = sum(1 for r in reviews if r.decision == ReviewDecision.REJECTED)
    unknown = sum(1 for r in reviews if r.decision == ReviewDecision.UNKNOWN)
    abstentions = sum(1 for f in findings if f.abstained)

    return {
        "invalid_schema_count": invalid_schema_count,
        "unsupported_evidence_count": unsupported_evidence_count,
        "hallucinated_id_count": hallucinated_id_count,
        "duplicate_count": duplicate_count,
        "abstention_count": abstentions,
        "review_count": len(reviews),
        "confirmed_count": confirmed,
        "rejected_count": rejected,
        "unknown_review_count": unknown,
        "reviewer_correction_count": corrections,
        "total_verification_active_seconds": round(total_active_seconds, 2),
        "mean_verification_seconds": safe_div(total_active_seconds, len(reviews)),
    }


def summary_to_metric_records(
    summary: EvaluationSummary,
    experiment_id: UUID,
    run_id: UUID | None = None,
    scope: str = "aggregate",
) -> list[MetricRecord]:
    """Convert EvaluationSummary into versioned MetricRecord objects."""
    pairs = [
        ("precision", summary.precision, summary.tp + summary.fp),
        ("candidate_precision_lower_bound", summary.candidate_precision_lower_bound, summary.tp + summary.fp + summary.pending_review),
        ("recall", summary.recall, summary.tp + summary.fn),
        ("f1", summary.f1, (2 * summary.tp + summary.fp + summary.fn)),
        ("false_discovery_rate", summary.false_discovery_rate, summary.tp + summary.fp),
        ("coverage", summary.coverage, summary.confirmed_present_total),
        ("abstention_rate", summary.abstention_rate, summary.total_candidates + summary.abstentions),
    ]
    return [
        MetricRecord(
            experiment_id=experiment_id,
            run_id=run_id,
            name=name,
            value=val,
            denominator=den,
            scope=scope,
        )
        for name, val, den in pairs
    ]

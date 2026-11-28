"""Evaluation engine for RQ1 (performance), RQ2 (additional findings), and RQ3 (limitations).

Undefined denominators always return None (null), never 0.0 or fabricated values.
Unknown ground-truth records are reported separately and never treated as negative.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from aipt.schemas import (
    Finding,
    GroundTruthRecord,
    LabelState,
    MetricRecord,
    ReviewDecision,
    ReviewRecord,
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
    unknown_matched: int
    abstentions: int
    total_candidates: int
    precision: float | None
    recall: float | None
    f1: float | None
    false_discovery_rate: float | None
    coverage: float | None
    abstention_rate: float | None


def evaluate_findings(
    findings: list[Finding],
    ground_truth: list[GroundTruthRecord],
) -> EvaluationSummary:
    """Evaluate canonical findings against frozen ground truth.

    Canonical identity match: Finding.canonical_key == GroundTruthRecord.canonical_key.
    GroundTruthRecord with state=UNKNOWN is counted in unknown_matched, not FP.
    """
    truth_by_key: dict[str, GroundTruthRecord] = {gt.canonical_key: gt for gt in ground_truth}
    present_keys = {k for k, gt in truth_by_key.items() if gt.state == LabelState.PRESENT}
    absent_keys = {k for k, gt in truth_by_key.items() if gt.state == LabelState.ABSENT}
    unknown_keys = {k for k, gt in truth_by_key.items() if gt.state == LabelState.UNKNOWN}

    abstentions = sum(1 for f in findings if f.abstained)
    active = [f for f in findings if not f.abstained]
    pred_keys = {f.canonical_key for f in active}

    tp = len(pred_keys & present_keys)
    # Any predicted key that is confirmed ABSENT or not in PRESENT/UNKNOWN is FP
    fp = len([k for k in pred_keys if k in absent_keys or (k not in present_keys and k not in unknown_keys)])
    fn = len(present_keys - pred_keys)
    unknown_matched = len(pred_keys & unknown_keys)

    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = (
        safe_div(2 * precision * recall, precision + recall)
        if precision is not None and recall is not None and (precision + recall) > 0
        else (0.0 if precision == 0.0 and recall == 0.0 else None)
    )
    fdr = safe_div(fp, tp + fp)
    coverage = safe_div(tp + fp + unknown_matched, len(present_keys) + len(absent_keys))
    abstention_rate = safe_div(abstentions, len(findings))

    return EvaluationSummary(
        tp=tp,
        fp=fp,
        fn=fn,
        unknown_matched=unknown_matched,
        abstentions=abstentions,
        total_candidates=len(active),
        precision=precision,
        recall=recall,
        f1=f1,
        false_discovery_rate=fdr,
        coverage=coverage,
        abstention_rate=abstention_rate,
    )


def compute_rq2_additional_findings(
    model_findings: list[Finding],
    manual_findings: list[Finding],
    ground_truth: list[GroundTruthRecord],
) -> dict[str, Any]:
    """Compute RQ2: verified additional findings beyond manual baseline."""
    present_keys = {gt.canonical_key for gt in ground_truth if gt.state == LabelState.PRESENT}
    model_keys = {f.canonical_key for f in model_findings if not f.abstained}
    manual_keys = {f.canonical_key for f in manual_findings if not f.abstained}

    verified_model = model_keys & present_keys
    verified_manual = manual_keys & present_keys

    verified_additional = sorted(verified_model - verified_manual)
    missed_manual = sorted(verified_manual - verified_model)
    additional_candidates = sorted(model_keys - manual_keys)

    return {
        "verified_additional_count": len(verified_additional),
        "verified_additional_keys": verified_additional,
        "missed_manual_count": len(missed_manual),
        "missed_manual_keys": missed_manual,
        "additional_candidate_count": len(additional_candidates),
        "additional_candidate_precision": safe_div(len(verified_additional), len(additional_candidates)),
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
        ("recall", summary.recall, summary.tp + summary.fn),
        ("f1", summary.f1, (2 * summary.tp + summary.fp + summary.fn)),
        ("false_discovery_rate", summary.false_discovery_rate, summary.tp + summary.fp),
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

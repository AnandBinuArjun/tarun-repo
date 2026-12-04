"""Research tests for evaluation metrics, zero-denominator nulls, and unknown handling."""

from __future__ import annotations

from uuid import uuid4

from aipt.evaluate import evaluate_findings
from aipt.schemas import AdjudicationState, Finding, GroundTruthRecord, Severity


def test_evaluation_precision_recall_f1_coverage_exact() -> None:
    gt = [
        GroundTruthRecord(target_alias="bloghub-lab-01", snapshot_id="s1", component="c1", location="/a", cwe="CWE-89", state=AdjudicationState.CONFIRMED_PRESENT, verifier="v"),
        GroundTruthRecord(target_alias="bloghub-lab-01", snapshot_id="s1", component="c2", location="/b", cwe="CWE-79", state=AdjudicationState.CONFIRMED_PRESENT, verifier="v"),
        GroundTruthRecord(target_alias="bloghub-lab-01", snapshot_id="s2", component="c3", location="/c", cwe="CWE-22", state=AdjudicationState.CONFIRMED_ABSENT, verifier="v"),
    ]
    preds = [
        Finding(run_id=uuid4(), target_alias="bloghub-lab-01", snapshot_id="s1", component="c1", location="/a", cwe="CWE-89", severity=Severity.HIGH, confidence=0.9, evidence_ids=[uuid4()], rationale="ok", abstained=False, model_version="m"),
        Finding(run_id=uuid4(), target_alias="bloghub-lab-01", snapshot_id="s2", component="c3", location="/c", cwe="CWE-22", severity=Severity.LOW, confidence=0.5, evidence_ids=[uuid4()], rationale="fp", abstained=False, model_version="m"),
    ]
    s = evaluate_findings(preds, gt, observation_count=4)
    assert s.tp == 1
    assert s.fp == 1
    assert s.fn == 1
    assert s.precision == 0.5
    assert s.recall == 0.5
    assert s.f1 == 0.5
    assert s.coverage == 0.5
    assert s.candidate_output_rate == 0.5

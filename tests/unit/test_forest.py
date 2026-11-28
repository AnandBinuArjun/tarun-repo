"""Unit tests for Phase 3 VulnForest, shared features, rule baseline, and evaluation metrics."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import numpy as np
import pytest

from aipt.evaluate import evaluate_findings, safe_div
from aipt.features import DeterministicRuleBaseline, build_label_matrix, build_shared_preprocessor, observations_to_dataframe
from aipt.ingest import import_ground_truth, import_labels, import_observations
from aipt.schemas import EvidenceType, Finding, GroundTruthRecord, LabelState, Observation, Severity
from aipt.split import create_grouped_split
from aipt.train_forest import UntrustedArtifactError, predict_vuln_forest, train_vuln_forest

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_label_matrix_masks_unknown_separately_from_absent() -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    lm = build_label_matrix(obs, labels)
    # Observation 6 (index 5) has CWE-22 = UNKNOWN
    cwe22_idx = lm.cwe_classes.index("CWE-22")
    assert lm.mask[5, cwe22_idx] is np.False_


def test_vuln_forest_train_predict_deterministic_and_tamper_check(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    split = create_grouped_split(obs, seed=42)

    art_dir = tmp_path / "forest_art"
    manifest = train_vuln_forest(
        obs,
        labels,
        split,
        art_dir,
        seed=42,
        n_estimators=20,
        max_depth=5,
        calibrate_probabilities=False,
    )
    assert manifest.feature_count > 0
    assert (art_dir / "vuln_forest.joblib").exists()
    assert (art_dir / "manifest.json").exists()

    exp_id = uuid4()
    test_obs = [o for o in obs if split.observation_splits[str(o.observation_id)].value == "test"]
    run1, raw1, f1 = predict_vuln_forest(test_obs, art_dir, exp_id)
    run2, raw2, f2 = predict_vuln_forest(test_obs, art_dir, exp_id)

    assert run1.method.value == "vuln_forest"
    assert [r.payload for r in raw1] == [r.payload for r in raw2]
    assert len(f1) == len(f2)

    # Tampering with joblib file must raise UntrustedArtifactError
    (art_dir / "vuln_forest.joblib").write_bytes(b"tampered-checkpoint")
    with pytest.raises(UntrustedArtifactError):
        predict_vuln_forest(test_obs, art_dir, exp_id)


def test_deterministic_rule_baseline() -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    baseline = DeterministicRuleBaseline()
    run, raw_preds, findings = baseline.predict(obs, uuid4())
    assert run.method.value == "rule_baseline"
    assert len(raw_preds) == len(obs)
    assert any(f.cwe == "CWE-89" for f in findings)


def test_evaluate_zero_denominator_returns_none() -> None:
    assert safe_div(0, 0) is None
    summary = evaluate_findings([], [])
    assert summary.precision is None
    assert summary.recall is None
    assert summary.false_discovery_rate is None
    assert summary.abstention_rate is None


def test_evaluate_unknown_ground_truth_reported_separately() -> None:
    gt = import_ground_truth(FIXTURES_DIR / "synthetic_ground_truth.json")
    unk_gt = next(g for g in gt if g.state == LabelState.UNKNOWN)
    finding_on_unk = Finding(
        run_id=uuid4(),
        target_alias=unk_gt.target_alias,
        snapshot_id=unk_gt.snapshot_id,
        component=unk_gt.component,
        location=unk_gt.location,
        cwe=unk_gt.cwe,
        severity=Severity.LOW,
        confidence=0.6,
        evidence_ids=[uuid4()],
        rationale="Candidate on unknown ground truth",
        abstained=False,
        model_version="test",
    )
    summary = evaluate_findings([finding_on_unk], gt)
    assert summary.unknown_matched == 1
    assert summary.fp == 0


def test_vuln_forest_shapes_unseen_categories_and_abstain_single_label(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    split = create_grouped_split(obs, seed=42)

    # Check shared preprocessor shape with and without TF-IDF
    df = observations_to_dataframe(obs)
    prep_no_tfidf = build_shared_preprocessor(include_tfidf=False, scale_numeric=False)
    X_no_tfidf = prep_no_tfidf.fit_transform(df)
    assert X_no_tfidf.shape[0] == len(obs)
    assert X_no_tfidf.shape[1] >= 3

    art_dir = tmp_path / "forest_unseen"
    manifest = train_vuln_forest(
        obs,
        labels,
        split,
        art_dir,
        seed=42,
        n_estimators=20,
        max_depth=5,
        calibrate_probabilities=False,
    )
    # CWE-22 only has single-class known training labels in synthetic split -> must abstain
    assert "CWE-22" in manifest.abstain_classes
    assert (art_dir / "permutation_importance.json").exists()
    assert "scikit_learn" in manifest.versions

    # Unseen categories at inference time (new language + new source) must not fail
    unseen_text = "Unseen Rust service handler reading request parameter."
    unseen_obs = Observation(
        target_alias="unseen-lab-01",
        snapshot_id="snap-unseen-v1",
        family_id="fam-unseen",
        evidence_type=EvidenceType.SOURCE_SNIPPET,
        sanitised_text=unseen_text,
        structured_features={"language": "rust", "has_user_input": True, "status_code": 200},
        source="unseen_custom_scanner_export",
        sha256=Observation.compute_content_sha256(
            "unseen-lab-01",
            "snap-unseen-v1",
            "fam-unseen",
            EvidenceType.SOURCE_SNIPPET,
            unseen_text,
            {"language": "rust", "has_user_input": True, "status_code": 200},
            "unseen_custom_scanner_export",
        ),
        is_synthetic=True,
    )
    run, raw_preds, _ = predict_vuln_forest([unseen_obs], art_dir, uuid4())
    assert run.status.value == "completed"
    assert len(raw_preds) == 1
    assert raw_preds[0].payload["probabilities"]["CWE-22"] is None

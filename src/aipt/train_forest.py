"""Model 1 — VulnForest: One-vs-Rest Random Forest with grouped validation and SHA-256 artifact checks.

Preprocessing is fit strictly on training data.
Unknown labels are masked per class.
Classes without both positive and negative training examples abstain cleanly.
Never load untrusted joblib checkpoints: SHA-256 is verified against the manifest before loading.
"""

from __future__ import annotations

import json
import platform
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import joblib
import numpy as np
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score

from aipt.features import build_label_matrix, build_shared_preprocessor, observations_to_dataframe
from aipt.schemas import (
    Finding,
    LabelRecord,
    Observation,
    RawPrediction,
    RunMethod,
    RunRecord,
    RunStatus,
    Severity,
    SplitManifest,
    SplitName,
    deduplicate_findings,
    sha256_hex,
    utc_now,
)

MODEL_VERSION = "VulnForest-1.0.0"


class UntrustedArtifactError(ValueError):
    """Raised when a model artifact fails SHA-256 integrity verification."""


def _select_best_threshold(y_true: np.ndarray, probs: np.ndarray, default: float = 0.50) -> float:
    if len(y_true) == 0 or len(np.unique(y_true)) < 2:
        return default
    best_thresh = default
    best_f1 = -1.0
    for thresh in np.linspace(0.20, 0.80, 13):
        preds = (probs >= thresh).astype(int)
        score = float(f1_score(y_true, preds, zero_division=0))
        if score > best_f1:
            best_f1 = score
            best_thresh = float(round(float(thresh), 4))
    return best_thresh


@dataclass
class VulnForestArtifactManifest:
    model_version: str
    seed: int
    split_manifest_hash: str
    cwe_classes: list[str]
    abstain_classes: list[str]
    thresholds: dict[str, float]
    calibrated_classes: list[str]
    pipeline_sha256: str
    feature_count: int
    importance_method: str
    top_features: list[dict[str, Any]]
    versions: dict[str, str]
    created_at_utc: str


def train_vuln_forest(
    observations: list[Observation],
    labels: list[LabelRecord],
    split_manifest: SplitManifest,
    artifact_dir: Path,
    *,
    seed: int = 42,
    n_estimators: int = 200,
    max_depth: int = 20,
    min_samples_split: int = 5,
    max_tfidf_features: int = 512,
    include_tfidf: bool = True,
    calibrate_probabilities: bool = True,
    min_calibration_samples: int = 20,
    tuning_grid: dict[str, list[int]] | None = None,
) -> VulnForestArtifactManifest:
    """Train one-vs-rest RandomForest classifiers on training split and tune thresholds on validation."""
    artifact_dir.mkdir(parents=True, exist_ok=True)

    train_obs = [
        o for o in observations if split_manifest.observation_splits.get(str(o.observation_id)) == SplitName.TRAIN
    ]
    val_obs = [
        o for o in observations if split_manifest.observation_splits.get(str(o.observation_id)) == SplitName.VALIDATION
    ]
    if not train_obs:
        raise ValueError("No training observations found in split_manifest")

    cwe_classes = sorted({lbl.vulnerability_class for lbl in labels})
    if not cwe_classes:
        raise ValueError("No CWE classes found in labels")

    preprocessor = build_shared_preprocessor(
        max_tfidf_features=max_tfidf_features,
        include_tfidf=include_tfidf,
        scale_numeric=False,
    )
    df_train = observations_to_dataframe(train_obs)
    X_train = preprocessor.fit_transform(df_train)
    train_lm = build_label_matrix(train_obs, labels, cwe_classes=cwe_classes)

    X_val = preprocessor.transform(observations_to_dataframe(val_obs)) if val_obs else np.empty((0, X_train.shape[1]))
    val_lm = build_label_matrix(val_obs, labels, cwe_classes=cwe_classes) if val_obs else None

    classifiers: dict[str, Any] = {}
    abstain_classes: list[str] = []
    thresholds: dict[str, float] = {}
    calibrated_classes: list[str] = []
    importances_accum = np.zeros(X_train.shape[1], dtype=float)
    perm_accum = np.zeros(X_train.shape[1], dtype=float)
    perm_models = 0
    active_models = 0

    grid_n = (tuning_grid or {}).get("n_estimators", [n_estimators])
    grid_d = (tuning_grid or {}).get("max_depth", [max_depth])

    for k_idx, cwe in enumerate(cwe_classes):
        tr_mask = train_lm.mask[:, k_idx]
        X_tr_k = X_train[tr_mask]
        y_tr_k = train_lm.y[tr_mask, k_idx]

        if len(y_tr_k) < 2 or len(np.unique(y_tr_k)) < 2:
            abstain_classes.append(cwe)
            thresholds[cwe] = 0.50
            continue

        best_clf: Any = None
        best_val_score = -1.0

        val_has_both = False
        X_va_k = np.empty((0, X_train.shape[1]))
        y_va_k = np.empty((0,), dtype=np.int8)
        if val_lm is not None and len(val_obs) > 0:
            va_mask = val_lm.mask[:, k_idx]
            X_va_k = X_val[va_mask]
            y_va_k = val_lm.y[va_mask, k_idx]
            val_has_both = len(y_va_k) >= 2 and len(np.unique(y_va_k)) >= 2

        for n_est in grid_n:
            for m_depth in grid_d:
                clf = RandomForestClassifier(
                    n_estimators=n_est,
                    max_depth=m_depth,
                    min_samples_split=min_samples_split,
                    class_weight="balanced",
                    random_state=seed,
                    n_jobs=1,
                )
                clf.fit(X_tr_k, y_tr_k)
                if val_has_both:
                    probs = clf.predict_proba(X_va_k)[:, 1]
                    score = float(f1_score(y_va_k, (probs >= 0.5).astype(int), zero_division=0))
                else:
                    score = 0.0
                if best_clf is None or score > best_val_score:
                    best_val_score = score
                    best_clf = clf

        importances_accum += best_clf.feature_importances_
        active_models += 1

        final_clf: Any = best_clf
        if calibrate_probabilities and val_has_both and len(y_va_k) >= min_calibration_samples:
            cal = CalibratedClassifierCV(best_clf, method="sigmoid", cv="prefit")
            cal.fit(X_va_k, y_va_k)
            final_clf = cal
            calibrated_classes.append(cwe)

        if val_has_both:
            va_probs = final_clf.predict_proba(X_va_k)[:, 1]
            thresholds[cwe] = _select_best_threshold(y_va_k, va_probs)
            perm = permutation_importance(
                final_clf,
                X_va_k,
                y_va_k,
                n_repeats=5,
                random_state=seed,
                n_jobs=1,
            )
            perm_accum += perm.importances_mean
            perm_models += 1
        else:
            thresholds[cwe] = 0.50

        classifiers[cwe] = final_clf

    feature_names = list(preprocessor.get_feature_names_out())
    top_features: list[dict[str, Any]] = []
    importance_method = "permutation_importance_validation" if perm_models > 0 else "gini_feature_importances"
    if perm_models > 0:
        mean_imp = perm_accum / perm_models
        top_idx = np.argsort(mean_imp)[::-1][:15]
        for idx in top_idx:
            top_features.append({"feature": str(feature_names[idx]), "importance": float(round(float(mean_imp[idx]), 6))})
    elif active_models > 0:
        mean_imp = importances_accum / active_models
        top_idx = np.argsort(mean_imp)[::-1][:15]
        for idx in top_idx:
            top_features.append({"feature": str(feature_names[idx]), "importance": float(round(float(mean_imp[idx]), 6))})

    (artifact_dir / "permutation_importance.json").write_text(
        json.dumps({"method": importance_method, "features": top_features}, indent=2),
        encoding="utf-8",
    )

    bundle = {
        "model_version": MODEL_VERSION,
        "seed": seed,
        "preprocessor": preprocessor,
        "classifiers": classifiers,
        "cwe_classes": cwe_classes,
        "abstain_classes": abstain_classes,
        "thresholds": thresholds,
    }
    pipeline_path = artifact_dir / "vuln_forest.joblib"
    joblib.dump(bundle, pipeline_path)
    pipeline_sha256 = sha256_hex(pipeline_path.read_bytes())

    versions = {
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "numpy": np.__version__,
        "joblib": joblib.__version__,
    }

    manifest = VulnForestArtifactManifest(
        model_version=MODEL_VERSION,
        seed=seed,
        split_manifest_hash=split_manifest.manifest_hash,
        cwe_classes=cwe_classes,
        abstain_classes=abstain_classes,
        thresholds=thresholds,
        calibrated_classes=calibrated_classes,
        pipeline_sha256=pipeline_sha256,
        feature_count=int(X_train.shape[1]),
        importance_method=importance_method,
        top_features=top_features,
        versions=versions,
        created_at_utc=utc_now().isoformat(),
    )
    (artifact_dir / "manifest.json").write_text(json.dumps(manifest.__dict__, indent=2), encoding="utf-8")
    return manifest


def _load_verified_bundle(artifact_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    manifest_path = artifact_dir / "manifest.json"
    pipeline_path = artifact_dir / "vuln_forest.joblib"
    if not manifest_path.exists() or not pipeline_path.exists():
        raise FileNotFoundError(f"Missing VulnForest artifacts in {artifact_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual_sha = sha256_hex(pipeline_path.read_bytes())
    if actual_sha != manifest["pipeline_sha256"]:
        raise UntrustedArtifactError(
            f"SHA-256 mismatch for {pipeline_path}: expected {manifest['pipeline_sha256']}, got {actual_sha}"
        )
    bundle = joblib.load(pipeline_path)
    return bundle, manifest


def predict_vuln_forest(
    observations: list[Observation],
    artifact_dir: Path,
    experiment_id: UUID,
) -> tuple[RunRecord, list[RawPrediction], list[Finding]]:
    """Run VulnForest inference on observations, returning RunRecord, raw predictions, and findings."""
    bundle, manifest = _load_verified_bundle(artifact_dir)
    run_id = uuid4()
    started = utc_now()
    t0 = time.perf_counter()

    preprocessor = bundle["preprocessor"]
    classifiers: dict[str, Any] = bundle["classifiers"]
    cwe_classes: list[str] = bundle["cwe_classes"]
    abstain_classes = set(bundle["abstain_classes"])
    thresholds: dict[str, float] = bundle["thresholds"]

    df = observations_to_dataframe(observations)
    X = preprocessor.transform(df)

    raw_preds: list[RawPrediction] = []
    findings: list[Finding] = []

    for idx, obs in enumerate(observations):
        row_x = X[idx : idx + 1]
        class_probs: dict[str, float | None] = {}
        predicted_cwes: list[tuple[str, float]] = []

        for cwe in cwe_classes:
            if cwe in abstain_classes or cwe not in classifiers:
                class_probs[cwe] = None
                continue
            prob = float(classifiers[cwe].predict_proba(row_x)[0, 1])
            class_probs[cwe] = round(prob, 6)
            if prob >= thresholds.get(cwe, 0.50):
                predicted_cwes.append((cwe, prob))

        raw_preds.append(
            RawPrediction(
                run_id=run_id,
                observation_id=obs.observation_id,
                payload={"probabilities": class_probs, "thresholds": thresholds},
            )
        )

        sf = obs.structured_features or {}
        comp = str(sf.get("component") or obs.source)
        loc = str(sf.get("location") or obs.snapshot_id)

        if not predicted_cwes:
            findings.append(
                Finding(
                    run_id=run_id,
                    target_alias=obs.target_alias,
                    snapshot_id=obs.snapshot_id,
                    component=comp,
                    location=loc,
                    cwe=cwe_classes[0],
                    severity=Severity.UNKNOWN,
                    confidence=None,
                    evidence_ids=[],
                    rationale="VulnForest abstained: no CWE class exceeded calibrated validation threshold.",
                    abstained=True,
                    model_version=manifest["model_version"],
                )
            )
        else:
            for cwe, prob in predicted_cwes:
                sev = Severity.HIGH if prob >= 0.75 else Severity.MEDIUM
                findings.append(
                    Finding(
                        run_id=run_id,
                        target_alias=obs.target_alias,
                        snapshot_id=obs.snapshot_id,
                        component=comp,
                        location=loc,
                        cwe=cwe,
                        severity=sev,
                        confidence=round(prob, 4),
                        evidence_ids=[obs.observation_id],
                        rationale=f"VulnForest predicted {cwe} with probability {prob:.4f} >= threshold {thresholds[cwe]:.2f}.",
                        abstained=False,
                        model_version=manifest["model_version"],
                    )
                )

    elapsed = time.perf_counter() - t0
    finished = utc_now()
    run = RunRecord(
        run_id=run_id,
        experiment_id=experiment_id,
        method=RunMethod.VULN_FOREST,
        model_version=manifest["model_version"],
        seed=manifest["seed"],
        status=RunStatus.COMPLETED,
        wall_seconds=round(elapsed, 4),
        started_at=started,
        finished_at=finished,
    )
    return run, raw_preds, deduplicate_findings(findings)

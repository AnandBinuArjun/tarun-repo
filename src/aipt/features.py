"""Shared feature extraction pipeline, tri-state label masking, and deterministic rule baseline.

Preprocessing is fit ONLY on training observations.
Unknown labels are masked out (mask=False), never treated as negative (absent).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from aipt.schemas import (
    Finding,
    LabelRecord,
    LabelState,
    Observation,
    RawPrediction,
    RunMethod,
    RunRecord,
    RunStatus,
    Severity,
    deduplicate_findings,
    utc_now,
)

NUMERIC_FEATURE_KEYS = ["status_code", "text_length", "token_count"]
CATEGORICAL_FEATURE_KEYS = ["evidence_type", "source", "language", "has_user_input"]


def observations_to_dataframe(observations: list[Observation]) -> pd.DataFrame:
    """Extract eligible non-leaky features from Observations into a DataFrame."""
    rows: list[dict[str, Any]] = []
    for obs in observations:
        sf = obs.structured_features or {}
        text = obs.sanitised_text or ""
        rows.append(
            {
                "observation_id": str(obs.observation_id),
                "sanitised_text": text,
                "evidence_type": obs.evidence_type.value,
                "source": obs.source,
                "language": str(sf.get("language", "unknown")),
                "has_user_input": str(sf.get("has_user_input", "unknown")).lower(),
                "status_code": float(sf["status_code"]) if "status_code" in sf and sf["status_code"] is not None else np.nan,
                "text_length": float(len(text)),
                "token_count": float(len(text.split())),
            }
        )
    return pd.DataFrame(rows)


def build_shared_preprocessor(
    *,
    max_tfidf_features: int = 512,
    tfidf_ngram_range: tuple[int, int] = (1, 2),
    min_df: int = 1,
    include_tfidf: bool = True,
    scale_numeric: bool = True,
) -> ColumnTransformer:
    """Build sklearn ColumnTransformer for numeric, categorical, and optional TF-IDF features."""
    num_steps: list[tuple[str, Any]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))
    numeric_pipe = Pipeline(num_steps)

    categorical_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    transformers: list[tuple[str, Any, Any]] = [
        ("num", numeric_pipe, NUMERIC_FEATURE_KEYS),
        ("cat", categorical_pipe, CATEGORICAL_FEATURE_KEYS),
    ]
    if include_tfidf:
        transformers.append(
            (
                "tfidf",
                TfidfVectorizer(
                    max_features=max_tfidf_features,
                    ngram_range=tfidf_ngram_range,
                    min_df=min_df,
                    lowercase=True,
                ),
                "sanitised_text",
            )
        )

    return ColumnTransformer(transformers=transformers, remainder="drop", sparse_threshold=0.0)


@dataclass
class LabelMatrix:
    """Multi-label target matrix with explicit boolean mask (True=known, False=unknown)."""

    cwe_classes: list[str]
    y: np.ndarray  # shape (N, K), int8 {0, 1}
    mask: np.ndarray  # shape (N, K), bool


def build_label_matrix(
    observations: list[Observation],
    labels: list[LabelRecord],
    cwe_classes: list[str] | None = None,
) -> LabelMatrix:
    """Align observations and tri-state labels into (y, mask) matrices.

    LabelState.UNKNOWN sets mask[i, k] = False so it is excluded from loss/training.
    """
    if cwe_classes is None:
        cwe_classes = sorted({lbl.vulnerability_class for lbl in labels})

    cwe_to_idx = {cwe: idx for idx, cwe in enumerate(cwe_classes)}
    obs_to_idx = {obs.observation_id: idx for idx, obs in enumerate(observations)}

    n_obs = len(observations)
    n_cls = len(cwe_classes)
    y = np.zeros((n_obs, n_cls), dtype=np.int8)
    mask = np.zeros((n_obs, n_cls), dtype=bool)

    for lbl in labels:
        row_idx = obs_to_idx.get(lbl.observation_id)
        col_idx = cwe_to_idx.get(lbl.vulnerability_class)
        if row_idx is None or col_idx is None:
            continue
        if lbl.present == LabelState.PRESENT:
            y[row_idx, col_idx] = 1
            mask[row_idx, col_idx] = True
        elif lbl.present == LabelState.ABSENT:
            y[row_idx, col_idx] = 0
            mask[row_idx, col_idx] = True
        elif lbl.present == LabelState.UNKNOWN:
            mask[row_idx, col_idx] = False

    return LabelMatrix(cwe_classes=cwe_classes, y=y, mask=mask)


class DeterministicRuleBaseline:
    """Deterministic non-AI rule baseline as a secondary experimental control."""

    model_version = "DeterministicRuleBaseline-1.0.0"

    def predict(
        self,
        observations: list[Observation],
        experiment_id: UUID,
    ) -> tuple[RunRecord, list[RawPrediction], list[Finding]]:
        from uuid import uuid4

        run_id = uuid4()
        started = utc_now()
        raw_preds: list[RawPrediction] = []
        findings: list[Finding] = []

        for obs in observations:
            text_l = obs.sanitised_text.lower()
            sf = obs.structured_features or {}
            comp = str(sf.get("component") or obs.source)
            loc = str(sf.get("location") or obs.snapshot_id)
            matched_cwes: list[tuple[str, Severity, str]] = []

            if ("select " in text_l or "sql" in text_l) and sf.get("uses_prepared_stmt") is False:
                matched_cwes.append(("CWE-89", Severity.HIGH, "Rule: SQL keywords with uses_prepared_stmt=False"))
            if ("innerhtml" in text_l or "script" in text_l or "unescaped" in text_l) and sf.get("uses_output_encoding") is False:
                matched_cwes.append(("CWE-79", Severity.MEDIUM, "Rule: DOM/HTML sink with uses_output_encoding=False"))
            if ("filename" in text_l or "path" in text_l) and sf.get("uses_path_canonicalization") is False and sf.get("has_user_input") is True:
                matched_cwes.append(("CWE-22", Severity.HIGH, "Rule: File path handling with uses_path_canonicalization=False"))
            if ("hardcoded" in text_l or "credential" in text_l) and sf.get("uses_secret_manager") is False:
                matched_cwes.append(("CWE-798", Severity.HIGH, "Rule: Credential indicator with uses_secret_manager=False"))

            raw_preds.append(
                RawPrediction(
                    run_id=run_id,
                    observation_id=obs.observation_id,
                    payload={"matched_cwes": [m[0] for m in matched_cwes]},
                )
            )
            if not matched_cwes:
                findings.append(
                    Finding(
                        run_id=run_id,
                        target_alias=obs.target_alias,
                        snapshot_id=obs.snapshot_id,
                        component=comp,
                        location=loc,
                        cwe="CWE-89",
                        severity=Severity.UNKNOWN,
                        confidence=None,
                        evidence_ids=[],
                        rationale="Rule baseline abstained: no deterministic rule matched.",
                        abstained=True,
                        model_version=self.model_version,
                    )
                )
            else:
                for cwe, sev, reason in matched_cwes:
                    findings.append(
                        Finding(
                            run_id=run_id,
                            target_alias=obs.target_alias,
                            snapshot_id=obs.snapshot_id,
                            component=comp,
                            location=loc,
                            cwe=cwe,
                            severity=sev,
                            confidence=None,
                            evidence_ids=[obs.observation_id],
                            rationale=reason,
                            abstained=False,
                            model_version=self.model_version,
                        )
                    )

        finished = utc_now()
        run = RunRecord(
            run_id=run_id,
            experiment_id=experiment_id,
            method=RunMethod.RULE_BASELINE,
            model_version=self.model_version,
            seed=None,
            status=RunStatus.COMPLETED,
            wall_seconds=(finished - started).total_seconds(),
            started_at=started,
            finished_at=finished,
        )
        return run, raw_preds, deduplicate_findings(findings)

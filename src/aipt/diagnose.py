"""Deterministic diagnostic tool for comparing Finding canonical keys against GroundTruthRecord keys.

Prints side-by-side field-level diffs (target_alias, snapshot_id, component, location, cwe)
to diagnose zero-TP mismatches without modifying labels.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from aipt.schemas import Finding, GroundTruthRecord


@dataclass
class DiagnosticReport:
    total_findings: int
    total_ground_truth: int
    exact_matches: int
    mismatch_counts: dict[str, int]
    sample_diffs: list[dict[str, Any]]


def diagnose_canonical_mismatches(
    findings: list[Finding],
    ground_truth: list[GroundTruthRecord],
    *,
    max_samples: int = 10,
) -> DiagnosticReport:
    """Compare active findings against ground truth by target+snapshot+CWE and record field diffs."""
    gt_by_key = {gt.canonical_key: gt for gt in ground_truth}
    gt_by_tsc: dict[tuple[str, str, str], list[GroundTruthRecord]] = {}
    for gt in ground_truth:
        k = (gt.target_alias.lower(), gt.snapshot_id.lower(), gt.cwe.upper())
        gt_by_tsc.setdefault(k, []).append(gt)

    active = [f for f in findings if not f.abstained]
    exact_matches = 0
    mismatch_counts = {
        "target_alias": 0,
        "snapshot_id": 0,
        "component": 0,
        "location": 0,
        "cwe": 0,
        "no_target_snapshot_cwe_pair": 0,
    }
    sample_diffs: list[dict[str, Any]] = []

    for f in active:
        if f.canonical_key in gt_by_key:
            exact_matches += 1
            continue

        tsc = (f.target_alias.lower(), f.snapshot_id.lower(), f.cwe.upper())
        candidates = gt_by_tsc.get(tsc, [])
        if not candidates:
            # Try matching target+snapshot regardless of CWE
            ts_candidates = [
                g for g in ground_truth if g.target_alias.lower() == f.target_alias.lower() and g.snapshot_id.lower() == f.snapshot_id.lower()
            ]
            if ts_candidates:
                ref = ts_candidates[0]
                diffs = _field_diffs(f, ref)
                for field_name in diffs:
                    if field_name in mismatch_counts:
                        mismatch_counts[field_name] += 1
            else:
                ref = None
                diffs = {"target_snapshot": {"pred": f"{f.target_alias}|{f.snapshot_id}", "truth": None}}
                mismatch_counts["no_target_snapshot_cwe_pair"] += 1
        else:
            ref = candidates[0]
            diffs = _field_diffs(f, ref)
            for field_name in diffs:
                if field_name in mismatch_counts:
                    mismatch_counts[field_name] += 1

        if len(sample_diffs) < max_samples:
            sample_diffs.append(
                {
                    "pred_canonical_key": f.canonical_key,
                    "truth_canonical_key": ref.canonical_key if ref else None,
                    "field_diffs": diffs,
                }
            )

    return DiagnosticReport(
        total_findings=len(active),
        total_ground_truth=len(ground_truth),
        exact_matches=exact_matches,
        mismatch_counts=mismatch_counts,
        sample_diffs=sample_diffs,
    )


def _field_diffs(f: Finding, gt: GroundTruthRecord) -> dict[str, dict[str, str]]:
    diffs: dict[str, dict[str, str]] = {}
    for field in ("target_alias", "snapshot_id", "component", "location", "cwe"):
        pv = str(getattr(f, field)).strip().lower()
        tv = str(getattr(gt, field)).strip().lower()
        if pv != tv:
            diffs[field] = {"pred": str(getattr(f, field)), "truth": str(getattr(gt, field))}
    return diffs


def _migrate_v1_record(item: dict[str, Any]) -> dict[str, Any]:
    """Migrate legacy v1 Finding/GroundTruthRecord dict to v2 canonical_key before validation."""
    migrated = dict(item)
    migrated.pop("canonical_key", None)
    return migrated


def diagnose_files(findings_path: Path, ground_truth_path: Path) -> DiagnosticReport:
    raw_findings = json.loads(findings_path.read_text(encoding="utf-8"))
    findings = [Finding.model_validate(_migrate_v1_record(x)) for x in raw_findings]
    gt_raw = json.loads(ground_truth_path.read_text(encoding="utf-8"))
    gt_items = gt_raw.get("ground_truth") if isinstance(gt_raw, dict) else gt_raw
    ground_truth = [GroundTruthRecord.model_validate(_migrate_v1_record(x)) for x in gt_items]
    return diagnose_canonical_mismatches(findings, ground_truth)

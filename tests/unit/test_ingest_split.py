"""Unit tests for Phase 2 ingestion, label import, grouped splitting, and manual baseline."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest

from aipt.ingest import (
    IngestionError,
    import_ground_truth,
    import_labels,
    import_observations,
    ingest_manual_baseline,
)
from aipt.schemas import LabelState, Observation, SplitName
from aipt.split import SplitError, create_grouped_split

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_import_observations_and_labels_from_synthetic_fixtures() -> None:
    res = import_observations(FIXTURES_DIR / "synthetic_observations.json")
    assert len(res.accepted) == 11
    assert len(res.rejected) == 0
    assert res.duplicates_skipped == 0
    assert len(res.batch_sha256) == 64

    valid_ids = {o.observation_id for o in res.accepted}
    labels, rej = import_labels(FIXTURES_DIR / "synthetic_labels.json", valid_ids)
    assert len(labels) == 11
    assert len(rej) == 0
    assert any(l.present == LabelState.UNKNOWN for l in labels)

    gt = import_ground_truth(FIXTURES_DIR / "synthetic_ground_truth.json")
    assert len(gt) == 11


def test_import_rejects_tampered_hash_and_secrets_and_duplicates(tmp_path: Path) -> None:
    obs_data = json.loads((FIXTURES_DIR / "synthetic_observations.json").read_text(encoding="utf-8"))
    items = obs_data["observations"][:2]

    # Duplicate of item 0
    dup = dict(items[0])
    # Tampered hash on item 1
    tampered = dict(items[1])
    tampered["sanitised_text"] = "Modified text without updating sha256"
    # Secret pattern with valid hash
    secret_text = "-----BEGIN RSA PRIVATE KEY-----\nMIIEpAIBAAKCAQEA...\n-----END RSA PRIVATE KEY-----"
    secret_item = {
        "target_alias": "secret-lab",
        "snapshot_id": "snap-1",
        "family_id": "fam-secret",
        "evidence_type": "config_snippet",
        "sanitised_text": secret_text,
        "structured_features": {},
        "source": "export",
        "sha256": Observation.compute_content_sha256(
            "secret-lab", "snap-1", "fam-secret", "config_snippet", secret_text, {}, "export"
        ),
    }

    batch_file = tmp_path / "batch.json"
    batch_file.write_text(json.dumps({"observations": [items[0], dup, tampered, secret_item]}), encoding="utf-8")

    res = import_observations(batch_file)
    assert len(res.accepted) == 1
    assert res.duplicates_skipped == 1
    reasons = {r["reason"] for r in res.rejected}
    assert "sha256_mismatch" in reasons
    assert "unsanitised_secret_detected" in reasons


def test_import_rejects_oversized_and_path_traversal(tmp_path: Path) -> None:
    small_file = tmp_path / "small.json"
    small_file.write_text("{}", encoding="utf-8")
    with pytest.raises(IngestionError, match="maximum size"):
        import_observations(small_file, max_bytes=1)

    outside = tmp_path / "outside.json"
    outside.write_text("[]", encoding="utf-8")
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    with pytest.raises(IngestionError, match="Path traversal"):
        import_observations(outside, allowed_root=allowed)


def test_grouped_split_disjoint_and_deterministic() -> None:
    res = import_observations(FIXTURES_DIR / "synthetic_observations.json")
    m1 = create_grouped_split(res.accepted, seed=42, group_by="family_id")
    m2 = create_grouped_split(res.accepted, seed=42, group_by="family_id")

    assert m1.manifest_hash == m2.manifest_hash
    assert set(m1.train_groups).isdisjoint(m1.validation_groups)
    assert set(m1.train_groups).isdisjoint(m1.test_groups)
    assert set(m1.validation_groups).isdisjoint(m1.test_groups)
    assert len(m1.observation_splits) == len(res.accepted)
    assert SplitName.TRAIN in m1.observation_splits.values()
    assert SplitName.VALIDATION in m1.observation_splits.values()
    assert SplitName.TEST in m1.observation_splits.values()


def test_grouped_split_rejects_too_few_groups_or_cross_split_duplicates() -> None:
    res = import_observations(FIXTURES_DIR / "synthetic_observations.json")
    single_family = [o for o in res.accepted if o.family_id == "fam-dvwa"]
    with pytest.raises(SplitError, match="At least 3 independent"):
        create_grouped_split(single_family)


def test_manual_baseline_ingestion_and_locking(tmp_path: Path) -> None:
    res = import_observations(FIXTURES_DIR / "synthetic_observations.json")
    valid_ids = {o.observation_id for o in res.accepted}
    first_obs = res.accepted[0]

    sub_payload = {
        "target_alias": first_obs.target_alias,
        "snapshot_id": first_obs.snapshot_id,
        "assessor_id": "assessor-01",
        "expertise_level": "intermediate",
        "time_budget_seconds": 1800,
        "active_seconds": 420.0,
        "elapsed_seconds": 450.0,
        "locked": True,
        "findings": [
            {
                "component": "sqli_module",
                "location": "/vulnerabilities/sqli/source/low.php",
                "cwe": "CWE-89",
                "severity": "high",
                "evidence_ids": [str(first_obs.observation_id)],
                "rationale": "Direct string concatenation in SQL query.",
            }
        ],
    }
    sub_file = tmp_path / "manual_sub.json"
    sub_file.write_text(json.dumps(sub_payload), encoding="utf-8")

    exp_id = uuid4()
    sub, run, raw_preds, findings = ingest_manual_baseline(sub_file, exp_id, valid_ids)
    assert sub.locked is True
    assert run.method.value == "manual"
    assert len(raw_preds) == 1
    assert len(findings) == 1
    assert findings[0].cwe == "CWE-89"
    assert findings[0].confidence is None

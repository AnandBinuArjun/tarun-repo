"""Integration tests for Phase 6 FastAPI + SQLAlchemy import -> run -> review -> export workflow."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.db import init_db
from backend.main import app

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_end_to_end_api_import_run_review_export(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_file = tmp_path / "test_api.db"
    monkeypatch.setenv("SYNC_DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    import backend.db as db_mod

    db_mod._engine = None
    db_mod._session_factory = None
    init_db()

    analyst_hdr = {"Authorization": f"Bearer {os.environ.get('AIPT_ANALYST_TOKEN', 'local-analyst-token-change-me')}"}
    reviewer_hdr = {"Authorization": f"Bearer {os.environ.get('AIPT_REVIEWER_TOKEN', 'local-reviewer-token-change-me')}"}

    obs_data = json.loads((FIXTURES_DIR / "synthetic_observations.json").read_text(encoding="utf-8"))
    gt_data = json.loads((FIXTURES_DIR / "synthetic_ground_truth.json").read_text(encoding="utf-8"))

    with TestClient(app) as client:
        # 1. Import observations
        r_imp = client.post("/observations/import", json={"observations": obs_data["observations"]}, headers=analyst_hdr)
        assert r_imp.status_code == 201
        assert r_imp.json()["accepted"] == 11

        # 2. Analyst cannot upload or read ground truth (403)
        r_gt_forbid = client.post("/ground-truth", json={"records": gt_data["ground_truth"]}, headers=analyst_hdr)
        assert r_gt_forbid.status_code == 403
        r_gt_get_forbid = client.get("/ground-truth", headers=analyst_hdr)
        assert r_gt_get_forbid.status_code == 403

        # 3. Reviewer uploads ground truth
        r_gt = client.post("/ground-truth", json={"records": gt_data["ground_truth"]}, headers=reviewer_hdr)
        assert r_gt.status_code == 201
        assert r_gt.json()["created"] == 11

        # 4. Create experiment
        r_exp = client.post(
            "/experiments",
            json={
                "name": "smoke-test-exp",
                "dataset": {"manifest_hash": "a" * 64, "split_manifest": {"synthetic": True}},
                "protocol": {"seed": 42},
            },
            headers=analyst_hdr,
        )
        assert r_exp.status_code == 201
        exp_id = r_exp.json()["experiment_id"]

        # 5. Execute rule baseline run
        r_run = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "rule_baseline", "execute_now": True},
            headers=analyst_hdr,
        )
        assert r_run.status_code == 201
        run_id = r_run.json()["run_id"]
        assert r_run.json()["findings_count"] > 0

        # 6. Reviewer inspects blinded findings and submits review
        r_findings = client.get(f"/runs/{run_id}/findings", headers=reviewer_hdr)
        assert r_findings.status_code == 200
        first_finding = r_findings.json()["items"][0]
        assert first_finding["model_identity"] == "blinded"

        r_rev = client.post(
            f"/findings/{first_finding['finding_id']}/reviews",
            json={
                "reviewer_pseudonym": "rev-01",
                "decision": "confirmed",
                "rationale": "Confirmed against sanitised observation.",
                "evidence_ids": first_finding["evidence_ids"],
                "active_seconds": 30.0,
            },
            headers=reviewer_hdr,
        )
        assert r_rev.status_code == 201

        # 7. Export CSV & JSON metrics
        r_metrics = client.get(f"/experiments/{exp_id}/metrics", headers=reviewer_hdr)
        assert r_metrics.status_code == 200
        assert len(r_metrics.json()["runs"]) == 1

        r_csv = client.get(f"/experiments/{exp_id}/export?fmt=csv", headers=reviewer_hdr)
        assert r_csv.status_code == 200
        assert "experiment_id,run_id,method" in r_csv.text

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
    monkeypatch.setenv("AIPT_ANALYST_TOKEN", "ephemeral-analyst-test-token-991a")
    monkeypatch.setenv("AIPT_REVIEWER_TOKEN", "ephemeral-reviewer-test-token-882b")
    monkeypatch.setenv("AIPT_EVALUATOR_TOKEN", "ephemeral-evaluator-test-token-773c")
    import backend.db as db_mod

    db_mod._engine = None
    db_mod._session_factory = None
    init_db()

    analyst_hdr = {"Authorization": "Bearer ephemeral-analyst-test-token-991a"}
    reviewer_hdr = {"Authorization": "Bearer ephemeral-reviewer-test-token-882b"}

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

        # 5. Execute rule baseline run + idempotency replay
        r_run = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "rule_baseline", "idempotency_key": "rules-1", "execute_now": True},
            headers=analyst_hdr,
        )
        assert r_run.status_code == 201
        run_id = r_run.json()["run_id"]
        assert r_run.json()["findings_count"] > 0

        r_replay = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "rule_baseline", "idempotency_key": "rules-1", "execute_now": True},
            headers=analyst_hdr,
        )
        assert r_replay.json()["run_id"] == run_id
        assert r_replay.json()["idempotent_replay"] is True

        # 5b. Train & execute VulnForest and VulnNeural via unified runner
        from aipt.ingest import import_labels, import_observations
        from aipt.split import create_grouped_split
        from aipt.train_forest import train_vuln_forest
        from aipt.train_neural import train_vuln_neural

        obs_list = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
        lbl_list, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs_list})
        split = create_grouped_split(obs_list, seed=42)

        forest_dir = tmp_path / "api_forest"
        f_manifest = train_vuln_forest(obs_list, lbl_list, split, forest_dir, seed=42, n_estimators=10, max_depth=4, calibrate_probabilities=False)
        r_reg = client.post(
            "/models",
            json={"name": "VulnForest", "version": f_manifest.model_version, "artifact_hash": f_manifest.pipeline_sha256},
            headers=analyst_hdr,
        )
        assert r_reg.status_code == 201

        r_forest = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "vuln_forest", "model_id": r_reg.json()["model_id"], "artifact_dir": str(forest_dir), "execute_now": True},
            headers=analyst_hdr,
        )
        assert r_forest.status_code == 201
        assert r_forest.json()["status"] == "completed"
        assert r_forest.json()["findings_count"] > 0

        neural_dir = tmp_path / "api_neural"
        train_vuln_neural(obs_list, lbl_list, split, neural_dir, seed=42, max_epochs=5, device="cpu")
        r_neural = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "vuln_neural", "artifact_dir": str(neural_dir), "execute_now": True},
            headers=analyst_hdr,
        )
        assert r_neural.status_code == 201
        assert r_neural.json()["status"] == "completed"

        # 5c. Queued run cancellation
        r_q = client.post(
            "/runs",
            json={"experiment_id": exp_id, "method": "rule_baseline", "execute_now": False},
            headers=analyst_hdr,
        )
        assert r_q.json()["status"] == "queued"
        r_cancel = client.post(f"/runs/{r_q.json()['run_id']}/cancel", headers=analyst_hdr)
        assert r_cancel.json()["status"] == "cancelled"

        # 5d. Health dependencies check
        r_dep = client.get("/health/dependencies")
        assert r_dep.status_code == 200
        assert r_dep.json()["database"] == "ok"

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
        assert len(r_metrics.json()["runs"]) == 4

        r_csv = client.get(f"/experiments/{exp_id}/export?fmt=csv", headers=reviewer_hdr)
        assert r_csv.status_code == 200
        assert "experiment_id,run_id,method" in r_csv.text

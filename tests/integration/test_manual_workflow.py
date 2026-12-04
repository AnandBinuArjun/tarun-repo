"""Integration tests for the timed manual penetration testing workflow."""

from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aipt.schemas import EvidenceType, Observation
from backend.db import init_db
from backend.main import app


def test_timed_manual_assessment_session_lifecycle_and_locking(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    if not os.environ.get("SYNC_DATABASE_URL", "").startswith("postgresql"):
        db_file = tmp_path / "manual_workflow.db"
        monkeypatch.setenv("SYNC_DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("AIPT_ANALYST_TOKEN", "ephemeral-analyst-manual-token-1234")
    monkeypatch.setenv("AIPT_EVALUATOR_TOKEN", "ephemeral-evaluator-manual-token-1234")
    import backend.db as db_mod

    db_mod._engine = None
    db_mod._session_factory = None
    init_db()

    uid = uuid4().hex[:8]
    obs_uuid = uuid4()
    obs_id = str(obs_uuid)
    manifest_hash = (uid * 8)[:64]
    sanitised_text = f"POST /login returned SQL syntax error on single quote ({uid})"
    structured_features = {"status_code": 500}
    obs_obj = Observation(
        observation_id=obs_uuid,
        target_alias="bloghub-lab-01",
        snapshot_id="snap-01",
        family_id="fam-bloghub-auth",
        evidence_type=EvidenceType.HTTP_RESPONSE,
        sanitised_text=sanitised_text,
        structured_features=structured_features,
        source="manual_http_log",
        sha256=Observation.compute_content_sha256(
            "bloghub-lab-01",
            "snap-01",
            "fam-bloghub-auth",
            EvidenceType.HTTP_RESPONSE,
            sanitised_text,
            structured_features,
            "manual_http_log",
        ),
        is_synthetic=True,
    )

    analyst_hdr = {"Authorization": "Bearer ephemeral-analyst-manual-token-1234"}
    with TestClient(app) as client:
        r_obs = client.post("/observations/import", json={"observations": [obs_obj.model_dump(mode="json")]}, headers=analyst_hdr)
        assert r_obs.status_code == 201
        assert r_obs.json()["accepted"] == 1

        r_exp = client.post(
            "/experiments",
            json={
                "name": f"Manual Timing Validation {uid}",
                "dataset": {"manifest_hash": manifest_hash, "split_manifest": {"train": [], "val": [], "test": ["fam-bloghub-auth"]}},
                "protocol": {"mode": "manual"},
            },
            headers=analyst_hdr,
        )
        assert r_exp.status_code == 201
        exp_data = r_exp.json()

        r_sess = client.post(
            "/manual/sessions",
            json={
                "experiment_id": exp_data["experiment_id"],
                "assessor_pseudonym": "assessor-alpha",
                "experience_level": "senior",
                "dataset_version_id": exp_data["dataset_id"],
                "snapshot_id": "snap-01",
            },
            headers=analyst_hdr,
        )
        assert r_sess.status_code == 201
        sid = r_sess.json()["session_id"]

        assert client.post(f"/manual/sessions/{sid}/start", headers=analyst_hdr).status_code == 200
        assert client.post(f"/manual/sessions/{sid}/pause", headers=analyst_hdr).status_code == 200
        assert client.post(f"/manual/sessions/{sid}/resume", headers=analyst_hdr).status_code == 200
        r_fin = client.post(
            f"/manual/sessions/{sid}/finish",
            json={"evidence_acquisition_seconds": 12.5, "finding_analysis_seconds": 30.0, "reporting_seconds": 10.0},
            headers=analyst_hdr,
        )
        assert r_fin.status_code == 200
        assert r_fin.json()["status"] == "finished"

        r_find = client.post(
            f"/manual/sessions/{sid}/findings",
            json={
                "findings": [
                    {
                        "target_alias": "bloghub-lab-01",
                        "component": "auth",
                        "location": "/login",
                        "cwe": "CWE-89",
                        "severity": "high",
                        "rationale": "SQL syntax error observed when submitting single quote in username.",
                        "evidence_ids": [obs_id],
                    }
                ]
            },
            headers=analyst_hdr,
        )
        assert r_find.status_code == 201
        assert r_find.json()["count"] == 1

        r_lock = client.post(f"/manual/sessions/{sid}/lock", headers=analyst_hdr)
        assert r_lock.status_code == 200
        assert r_lock.json()["status"] == "locked"
        assert len(r_lock.json()["submission_sha256"]) == 64

        # Locked baseline cannot be modified
        r_locked_edit = client.post(
            f"/manual/sessions/{sid}/findings",
            json={
                "findings": [
                    {
                        "target_alias": "bloghub-lab-01",
                        "component": "post",
                        "location": "/post/1",
                        "cwe": "CWE-79",
                        "severity": "medium",
                        "rationale": "Attempted post-lock edit should be rejected.",
                        "evidence_ids": [obs_id],
                    }
                ]
            },
            headers=analyst_hdr,
        )
        assert r_locked_edit.status_code == 409

        r_exp_out = client.get(f"/manual/sessions/{sid}/export", headers=analyst_hdr)
        assert r_exp_out.status_code == 200
        assert r_exp_out.json()["timing"]["assessor_pseudonym"] == "assessor-alpha"
        assert len(r_exp_out.json()["findings"]) == 1

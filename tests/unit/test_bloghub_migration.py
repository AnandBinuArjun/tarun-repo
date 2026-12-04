"""Tests for BlogHub-only architecture migration (portable for clean CI checkouts)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from aipt.ingest import IngestionError, import_observations
from aipt.lab_lifecycle import inspect_bloghub_lab
from aipt.rag import CorpusIsolationError, build_faiss_index, retrieve_top_k
from aipt.safety import LabScopePolicy, ScopeViolationError, validate_loopback_url
from aipt.schemas import EvidenceType, Observation
from backend.db import init_db
from backend.main import app


def _create_portable_bloghub_fixture(root: Path, *, include_db: bool = True) -> Path:
    """Create a deterministic portable BlogHub lab fixture in tmp_path."""
    src_dir = root / "source"
    data_dir = src_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (src_dir / "docker-compose.yml").write_text(
        'services:\n  app:\n    ports:\n      - "127.0.0.1:5001:5000"\n'
        "networks:\n  nua-lab-01-internal:\n    internal: true\n",
        encoding="utf-8",
    )
    if include_db:
        db_file = data_dir / "bloghub.db"
        conn = sqlite3.connect(db_file)
        conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL)")
        conn.execute("INSERT INTO users (id, username) VALUES (1, 'alice')")
        conn.commit()
        conn.close()
    return root


def test_bloghub_only_scope_and_loopback_url_validation() -> None:
    policy = LabScopePolicy()
    policy.check_target_alias("bloghub-lab-01", allow_synthetic=False)

    with pytest.raises(ScopeViolationError):
        policy.check_target_alias("dvwa-lab-01", allow_synthetic=False)
    with pytest.raises(ScopeViolationError):
        policy.check_target_alias("juiceshop-lab-01", allow_synthetic=False)

    assert validate_loopback_url("http://127.0.0.1:11434", allowed_ports={11434}) == "http://127.0.0.1:11434"
    with pytest.raises(ScopeViolationError):
        validate_loopback_url("http://127.0.0.1.attacker.com:11434", allowed_ports={11434})
    with pytest.raises(ScopeViolationError):
        validate_loopback_url("http://user@127.0.0.1:11434", allowed_ports={11434})
    with pytest.raises(ScopeViolationError):
        validate_loopback_url("http://127.0.0.1:8000", allowed_ports={11434})


def test_bloghub_lab_containment_and_snapshot_inspection(tmp_path: Path) -> None:
    lab_root = _create_portable_bloghub_fixture(tmp_path / "lab_ok", include_db=True)
    status = inspect_bloghub_lab(lab_root)
    assert status.lab_id == "bloghub-lab-01"
    assert status.target_url == "http://127.0.0.1:5001"
    assert status.reserved_api_port == 8000
    assert status.compose_loopback_bound is True
    assert status.compose_internal_network is True
    assert status.containment_ok is True
    assert status.snapshot.exists is True
    assert status.snapshot.sha256 is not None and len(status.snapshot.sha256) == 64

    missing_root = _create_portable_bloghub_fixture(tmp_path / "lab_missing_db", include_db=False)
    missing_status = inspect_bloghub_lab(missing_root)
    assert missing_status.snapshot.exists is False
    assert missing_status.snapshot.sha256 is None


def test_ingest_rejects_mixed_synthetic_and_real_and_out_of_scope(tmp_path: Path) -> None:
    t1 = "BlogHub synthetic observation."
    t2 = "BlogHub real observation."
    o1 = {
        "target_alias": "bloghub-lab-01",
        "snapshot_id": "snap-1",
        "family_id": "scenario-ssti",
        "evidence_type": "http_response",
        "sanitised_text": t1,
        "structured_features": {},
        "source": "export",
        "sha256": Observation.compute_content_sha256("bloghub-lab-01", "snap-1", "scenario-ssti", EvidenceType.HTTP_RESPONSE, t1, {}, "export"),
        "is_synthetic": True,
    }
    o2 = {
        "target_alias": "bloghub-lab-01",
        "snapshot_id": "snap-1",
        "family_id": "scenario-sqli",
        "evidence_type": "http_response",
        "sanitised_text": t2,
        "structured_features": {},
        "source": "export",
        "sha256": Observation.compute_content_sha256("bloghub-lab-01", "snap-1", "scenario-sqli", EvidenceType.HTTP_RESPONSE, t2, {}, "export"),
        "is_synthetic": False,
    }
    mixed_file = tmp_path / "mixed.json"
    mixed_file.write_text(json.dumps({"observations": [o1, o2]}), encoding="utf-8")
    with pytest.raises(IngestionError, match="Mixed synthetic and real"):
        import_observations(mixed_file, bloghub_only=True)


def test_rag_blocks_bloghub_source_and_verifies_chunks_integrity(tmp_path: Path) -> None:
    with pytest.raises(CorpusIsolationError):
        build_faiss_index([Path("bloghub-lab-master/reports/SSTI_Preview.json")], tmp_path / "bad")
    with pytest.raises(CorpusIsolationError):
        build_faiss_index([Path("data/evaluator_private/truth.json")], tmp_path / "bad2")

    corpus = Path("data/fixtures/synthetic_knowledge/cwe_reference.json")
    idx_dir = tmp_path / "good_idx"
    build_faiss_index([corpus], idx_dir)

    (idx_dir / "chunks.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="chunks.json SHA-256"):
        retrieve_top_k("SQL injection", idx_dir)


def test_lab_status_and_snapshot_verify_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lab_root = _create_portable_bloghub_fixture(tmp_path / "portable_lab", include_db=True)
    monkeypatch.setenv("AIPT_LAB_ROOT", str(lab_root))

    db_file = tmp_path / "lab_api.db"
    monkeypatch.setenv("SYNC_DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("AIPT_REVIEWER_TOKEN", "ephemeral-reviewer-lab-token-1234")
    import backend.db as db_mod

    db_mod._engine = None
    db_mod._session_factory = None
    init_db()

    hdr = {"Authorization": "Bearer ephemeral-reviewer-lab-token-1234"}
    with TestClient(app) as client:
        r_status = client.get("/lab/status", headers=hdr)
        assert r_status.status_code == 200
        data = r_status.json()
        assert data["lab_id"] == "bloghub-lab-01"
        assert data["containment_ok"] is True

        snap_sha = data["snapshot"]["sha256"]
        r_ver = client.post("/lab/snapshots/verify", json={"expected_sha256": snap_sha}, headers=hdr)
        assert r_ver.status_code == 200
        assert r_ver.json()["verified"] is True

        r_bad = client.post("/lab/snapshots/verify", json={"expected_sha256": "0" * 64}, headers=hdr)
        assert r_bad.status_code == 409

        # Missing snapshot DB -> 404
        missing_root = _create_portable_bloghub_fixture(tmp_path / "missing_lab", include_db=False)
        monkeypatch.setenv("AIPT_LAB_ROOT", str(missing_root))
        r_miss = client.post("/lab/snapshots/verify", json={"expected_sha256": "0" * 64}, headers=hdr)
        assert r_miss.status_code == 404

"""Unit tests for Phase 4 VulnNeural MLP training, masked loss, checkpoint roundtrip, and determinism."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest
import torch

from aipt.ingest import import_labels, import_observations
from aipt.split import create_grouped_split
from aipt.train_forest import UntrustedArtifactError
from aipt.train_neural import (
    masked_bce_with_logits_loss,
    predict_vuln_neural,
    train_vuln_neural,
)

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"


def test_masked_bce_ignores_unknown_labels() -> None:
    logits = torch.tensor([[2.0, -2.0], [100.0, -100.0]], dtype=torch.float32)
    targets = torch.tensor([[1.0, 0.0], [0.0, 1.0]], dtype=torch.float32)
    mask = torch.tensor([[1.0, 1.0], [0.0, 0.0]], dtype=torch.float32)
    loss = masked_bce_with_logits_loss(logits, targets, mask)
    assert torch.isfinite(loss)
    # Only row 0 contributes; row 1 has huge opposite targets but mask=0
    expected = masked_bce_with_logits_loss(logits[:1], targets[:1], mask[:1])
    assert torch.allclose(loss, expected)


def test_vuln_neural_train_predict_roundtrip_and_tamper_check(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    split = create_grouped_split(obs, seed=42)

    art_dir = tmp_path / "neural_art"
    manifest = train_vuln_neural(
        obs,
        labels,
        split,
        art_dir,
        seed=42,
        max_epochs=10,
        early_stopping_patience=5,
        device="cpu",
    )
    assert manifest.epochs_ran >= 1
    assert len(manifest.learning_curves["train_loss"]) == manifest.epochs_ran
    assert (art_dir / "vuln_neural.pt").exists()
    assert (art_dir / "vuln_neural.joblib").exists()
    assert len(manifest.joblib_bundle_sha256) == 64

    exp_id = uuid4()
    test_obs = [o for o in obs if split.observation_splits[str(o.observation_id)].value == "test"]
    run1, raw1, f1 = predict_vuln_neural(test_obs, art_dir, exp_id, device="cpu")
    run2, raw2, f2 = predict_vuln_neural(test_obs, art_dir, exp_id, device="cpu")

    assert run1.method.value == "vuln_neural"
    assert [r.payload for r in raw1] == [r.payload for r in raw2]
    assert len(f1) == len(f2)

    # Tampering with state_dict must fail SHA-256 verification
    (art_dir / "vuln_neural.pt").write_bytes(b"corrupted")
    with pytest.raises(UntrustedArtifactError):
        predict_vuln_neural(test_obs, art_dir, exp_id, device="cpu")


def test_vuln_neural_reproducibility_and_resource_logging(tmp_path: Path) -> None:
    obs = import_observations(FIXTURES_DIR / "synthetic_observations.json").accepted
    labels, _ = import_labels(FIXTURES_DIR / "synthetic_labels.json", {o.observation_id for o in obs})
    split = create_grouped_split(obs, seed=42)

    m1 = train_vuln_neural(obs, labels, split, tmp_path / "run1", seed=42, max_epochs=8, device="cpu")
    m2 = train_vuln_neural(obs, labels, split, tmp_path / "run2", seed=42, max_epochs=8, device="cpu")

    assert m1.state_dict_sha256 == m2.state_dict_sha256
    assert m1.learning_curves == m2.learning_curves
    assert m1.thresholds == m2.thresholds
    assert len(m1.feature_names) == m1.input_dim
    assert m1.resource_usage["wall_seconds"] >= 0.0
    assert m1.resource_usage["peak_cpu_memory_mb"] >= 0.0

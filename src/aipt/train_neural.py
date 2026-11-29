"""Model 2 — VulnNeural: PyTorch Multi-Label MLP with masked BCEWithLogitsLoss and early stopping.

Uses the exact same eligible feature pipeline and grouped split as VulnForest.
Unknown labels are masked out of the loss (never treated as negative).
Saves state_dict, preprocessing metadata, class mapping, thresholds, learning curves, and SHA-256 digests.
"""

from __future__ import annotations

import json
import platform
import time
import tracemalloc
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import joblib
import numpy as np
import sklearn
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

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
from aipt.train_forest import UntrustedArtifactError, _select_best_threshold

MODEL_VERSION = "VulnNeural-1.0.0"


class VulnMLP(nn.Module):
    """Multi-label MLP: input -> 128 -> ReLU -> Dropout(0.2) -> 64 -> ReLU -> Dropout(0.2) -> K."""

    def __init__(self, input_dim: int, num_classes: int, dropout: float = 0.2) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def resolve_device(device: str = "cpu") -> torch.device:
    """Resolve CPU-first execution device with optional GPU."""
    if device == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device)


def set_deterministic_seed(seed: int) -> None:
    """Pin Python/NumPy/PyTorch random seeds."""
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def masked_bce_with_logits_loss(
    logits: torch.Tensor,
    targets: torch.Tensor,
    mask: torch.Tensor,
    pos_weight: torch.Tensor | None = None,
) -> torch.Tensor:
    """Compute BCEWithLogitsLoss averaged strictly over known (mask == 1) entries."""
    criterion = nn.BCEWithLogitsLoss(reduction="none", pos_weight=pos_weight)
    loss_mat = criterion(logits, targets) * mask
    denom = mask.sum().clamp(min=1.0)
    return loss_mat.sum() / denom


@dataclass
class VulnNeuralArtifactManifest:
    model_version: str
    seed: int
    device: str
    split_manifest_hash: str
    input_dim: int
    feature_names: list[str]
    cwe_classes: list[str]
    thresholds: dict[str, float]
    epochs_ran: int
    best_val_loss: float
    learning_curves: dict[str, list[float]]
    resource_usage: dict[str, float]
    versions: dict[str, str]
    state_dict_sha256: str
    preprocessor_sha256: str
    joblib_bundle_sha256: str
    created_at_utc: str


def train_vuln_neural(
    observations: list[Observation],
    labels: list[LabelRecord],
    split_manifest: SplitManifest,
    artifact_dir: Path,
    *,
    seed: int = 42,
    dropout: float = 0.2,
    learning_rate: float = 0.001,
    weight_decay: float = 1e-4,
    batch_size: int = 32,
    max_epochs: int = 100,
    early_stopping_patience: int = 10,
    max_tfidf_features: int = 512,
    use_pos_weight: bool = True,
    device: str = "cpu",
) -> VulnNeuralArtifactManifest:
    """Train VulnNeural MLP on training split with early stopping on validation loss."""
    artifact_dir.mkdir(parents=True, exist_ok=True)
    set_deterministic_seed(seed)
    dev = resolve_device(device)
    t0 = time.perf_counter()
    tracemalloc.start()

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
        include_tfidf=True,
        scale_numeric=True,
    )
    X_train = preprocessor.fit_transform(observations_to_dataframe(train_obs)).astype(np.float32)
    train_lm = build_label_matrix(train_obs, labels, cwe_classes=cwe_classes)

    has_val = len(val_obs) > 0
    if has_val:
        X_val = preprocessor.transform(observations_to_dataframe(val_obs)).astype(np.float32)
        val_lm = build_label_matrix(val_obs, labels, cwe_classes=cwe_classes)
    else:
        X_val = np.empty((0, X_train.shape[1]), dtype=np.float32)
        val_lm = None

    pos_weight_tensor: torch.Tensor | None = None
    if use_pos_weight:
        pw_list: list[float] = []
        for k_idx in range(len(cwe_classes)):
            known = train_lm.mask[:, k_idx]
            yk = train_lm.y[known, k_idx]
            pos = float((yk == 1).sum())
            neg = float((yk == 0).sum())
            pw = (neg / pos) if (pos > 0 and neg > 0) else 1.0
            pw_list.append(min(pw, 10.0))
        pos_weight_tensor = torch.tensor(pw_list, dtype=torch.float32, device=dev)

    train_ds = TensorDataset(
        torch.from_numpy(X_train),
        torch.from_numpy(train_lm.y.astype(np.float32)),
        torch.from_numpy(train_lm.mask.astype(np.float32)),
    )
    gen = torch.Generator().manual_seed(seed)
    train_loader = DataLoader(train_ds, batch_size=min(batch_size, len(train_ds)), shuffle=True, generator=gen)

    model = VulnMLP(input_dim=X_train.shape[1], num_classes=len(cwe_classes), dropout=dropout).to(dev)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)

    best_val_loss = float("inf")
    best_state: dict[str, torch.Tensor] | None = None
    patience_counter = 0
    train_losses: list[float] = []
    val_losses: list[float] = []

    for epoch in range(1, max_epochs + 1):
        model.train()
        epoch_loss = 0.0
        batches = 0
        for bx, by, bmask in train_loader:
            bx, by, bmask = bx.to(dev), by.to(dev), bmask.to(dev)
            optimizer.zero_grad()
            logits = model(bx)
            loss = masked_bce_with_logits_loss(logits, by, bmask, pos_weight=pos_weight_tensor)
            if not torch.isfinite(loss):
                raise RuntimeError(f"Non-finite training loss at epoch {epoch}")
            loss.backward()
            optimizer.step()
            epoch_loss += float(loss.item())
            batches += 1

        mean_train_loss = epoch_loss / max(1, batches)
        train_losses.append(round(mean_train_loss, 6))

        if has_val and val_lm is not None and val_lm.mask.sum() > 0:
            model.eval()
            with torch.no_grad():
                vx = torch.from_numpy(X_val).to(dev)
                vy = torch.from_numpy(val_lm.y.astype(np.float32)).to(dev)
                vmask = torch.from_numpy(val_lm.mask.astype(np.float32)).to(dev)
                vlogits = model(vx)
                vloss = float(masked_bce_with_logits_loss(vlogits, vy, vmask, pos_weight=pos_weight_tensor).item())
        else:
            vloss = mean_train_loss

        val_losses.append(round(vloss, 6))
        if vloss < best_val_loss - 1e-6:
            best_val_loss = vloss
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            patience_counter = 0
        else:
            patience_counter += 1
            if patience_counter >= early_stopping_patience:
                break

    if best_state is not None:
        model.load_state_dict(best_state)

    # Validation-only threshold selection
    thresholds: dict[str, float] = {}
    if has_val and val_lm is not None:
        model.eval()
        with torch.no_grad():
            va_probs = torch.sigmoid(model(torch.from_numpy(X_val).to(dev))).cpu().numpy()
        for k_idx, cwe in enumerate(cwe_classes):
            vmask = val_lm.mask[:, k_idx]
            thresholds[cwe] = _select_best_threshold(val_lm.y[vmask, k_idx], va_probs[vmask, k_idx])
    else:
        thresholds = {cwe: 0.50 for cwe in cwe_classes}

    state_path = artifact_dir / "vuln_neural.pt"
    prep_path = artifact_dir / "preprocessor.joblib"
    joblib_bundle_path = artifact_dir / "vuln_neural.joblib"
    cpu_state = {k: v.detach().cpu() for k, v in model.state_dict().items()}
    torch.save(cpu_state, state_path)
    joblib.dump(preprocessor, prep_path)
    joblib.dump(
        {
            "model_version": MODEL_VERSION,
            "seed": seed,
            "input_dim": int(X_train.shape[1]),
            "cwe_classes": cwe_classes,
            "thresholds": thresholds,
            "preprocessor": preprocessor,
            "state_dict": cpu_state,
        },
        joblib_bundle_path,
    )

    state_sha = sha256_hex(state_path.read_bytes())
    prep_sha = sha256_hex(prep_path.read_bytes())
    joblib_sha = sha256_hex(joblib_bundle_path.read_bytes())
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    wall_seconds = round(time.perf_counter() - t0, 4)

    resource_usage: dict[str, float] = {
        "wall_seconds": wall_seconds,
        "peak_cpu_memory_mb": round(peak_bytes / (1024 * 1024), 4),
    }
    if dev.type == "cuda" and torch.cuda.is_available():
        resource_usage["peak_gpu_memory_mb"] = round(torch.cuda.max_memory_allocated(dev) / (1024 * 1024), 4)

    feature_names = [str(f) for f in preprocessor.get_feature_names_out()]
    versions = {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "scikit_learn": sklearn.__version__,
        "numpy": np.__version__,
    }

    manifest = VulnNeuralArtifactManifest(
        model_version=MODEL_VERSION,
        seed=seed,
        device=str(dev),
        split_manifest_hash=split_manifest.manifest_hash,
        input_dim=int(X_train.shape[1]),
        feature_names=feature_names,
        cwe_classes=cwe_classes,
        thresholds=thresholds,
        epochs_ran=len(train_losses),
        best_val_loss=round(best_val_loss, 6),
        learning_curves={"train_loss": train_losses, "val_loss": val_losses},
        resource_usage=resource_usage,
        versions=versions,
        state_dict_sha256=state_sha,
        preprocessor_sha256=prep_sha,
        joblib_bundle_sha256=joblib_sha,
        created_at_utc=utc_now().isoformat(),
    )
    (artifact_dir / "manifest.json").write_text(json.dumps(manifest.__dict__, indent=2), encoding="utf-8")
    return manifest


def _load_verified_neural(artifact_dir: Path, device: str = "cpu") -> tuple[VulnMLP, Any, dict[str, Any]]:
    manifest_path = artifact_dir / "manifest.json"
    state_path = artifact_dir / "vuln_neural.pt"
    prep_path = artifact_dir / "preprocessor.joblib"
    if not manifest_path.exists() or not state_path.exists() or not prep_path.exists():
        raise FileNotFoundError(f"Missing VulnNeural artifacts in {artifact_dir}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if sha256_hex(state_path.read_bytes()) != manifest["state_dict_sha256"]:
        raise UntrustedArtifactError("SHA-256 mismatch on VulnNeural state_dict")
    if sha256_hex(prep_path.read_bytes()) != manifest["preprocessor_sha256"]:
        raise UntrustedArtifactError("SHA-256 mismatch on VulnNeural preprocessor")

    preprocessor = joblib.load(prep_path)
    dev = resolve_device(device)
    model = VulnMLP(input_dim=manifest["input_dim"], num_classes=len(manifest["cwe_classes"]))
    state_dict = torch.load(state_path, map_location=dev, weights_only=True)
    model.load_state_dict(state_dict)
    model.to(dev)
    model.eval()
    return model, preprocessor, manifest


def predict_vuln_neural(
    observations: list[Observation],
    artifact_dir: Path,
    experiment_id: UUID,
    *,
    device: str = "cpu",
) -> tuple[RunRecord, list[RawPrediction], list[Finding]]:
    """Run deterministic VulnNeural inference on observations."""
    model, preprocessor, manifest = _load_verified_neural(artifact_dir, device=device)
    dev = resolve_device(device)
    run_id = uuid4()
    started = utc_now()
    t0 = time.perf_counter()

    X = preprocessor.transform(observations_to_dataframe(observations)).astype(np.float32)
    with torch.no_grad():
        probs = torch.sigmoid(model(torch.from_numpy(X).to(dev))).cpu().numpy()

    cwe_classes: list[str] = manifest["cwe_classes"]
    thresholds: dict[str, float] = manifest["thresholds"]
    raw_preds: list[RawPrediction] = []
    findings: list[Finding] = []

    for idx, obs in enumerate(observations):
        class_probs = {cwe: round(float(probs[idx, k]), 6) for k, cwe in enumerate(cwe_classes)}
        predicted = [(cwe, class_probs[cwe]) for cwe in cwe_classes if class_probs[cwe] >= thresholds.get(cwe, 0.50)]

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

        if not predicted:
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
                    rationale="VulnNeural abstained: no CWE class exceeded validation threshold.",
                    abstained=True,
                    model_version=manifest["model_version"],
                )
            )
        else:
            for cwe, prob in predicted:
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
                        rationale=f"VulnNeural predicted {cwe} with sigmoid probability {prob:.4f} >= threshold {thresholds[cwe]:.2f}.",
                        abstained=False,
                        model_version=manifest["model_version"],
                    )
                )

    elapsed = time.perf_counter() - t0
    finished = utc_now()
    run = RunRecord(
        run_id=run_id,
        experiment_id=experiment_id,
        method=RunMethod.VULN_NEURAL,
        model_version=manifest["model_version"],
        seed=manifest["seed"],
        status=RunStatus.COMPLETED,
        wall_seconds=round(elapsed, 4),
        started_at=started,
        finished_at=finished,
    )
    return run, raw_preds, deduplicate_findings(findings)

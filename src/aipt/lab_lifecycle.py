"""Operator-controlled BlogHub lab status, snapshot verification, and containment checks.

Distinguishes static compose configuration checks from live runtime containment
verification (which requires Docker inspection and fails closed when unavailable).
"""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from aipt.safety import LabScopePolicy
from aipt.schemas import sha256_hex


@dataclass
class BlogHubSnapshotStatus:
    db_path: str
    exists: bool
    sha256: str | None
    size_bytes: int


@dataclass
class LabContainmentStatus:
    lab_id: str
    target_url: str
    reserved_api_port: int
    compose_loopback_bound: bool
    compose_internal_network: bool
    docker_available: bool
    runtime_containment_verified: bool
    kill_switch_active: bool
    snapshot: BlogHubSnapshotStatus
    containment_ok: bool


def inspect_bloghub_lab(lab_root: Path | None = None) -> LabContainmentStatus:
    """Inspect BlogHub compose config, runtime Docker state (if present), and snapshot DB."""
    root = lab_root or Path(os.environ.get("AIPT_LAB_ROOT", "bloghub-lab-master"))
    policy = LabScopePolicy()
    kill_active = False
    try:
        policy.check_kill_switch()
    except Exception:
        kill_active = True

    compose_path = root / "source" / "docker-compose.yml"
    compose_loopback = False
    compose_internal = False
    if compose_path.exists():
        text = compose_path.read_text(encoding="utf-8")
        compose_loopback = "127.0.0.1:5001:5000" in text
        compose_internal = "internal: true" in text

    docker_available = shutil.which("docker") is not None
    runtime_verified = False
    if docker_available and not kill_active:
        try:
            proc = subprocess.run(
                ["docker", "ps", "--filter", "name=nua-lab-01-app", "--format", "{{.Ports}}"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if proc.returncode == 0 and "127.0.0.1:5001->5000" in proc.stdout:
                runtime_verified = True
        except Exception:
            runtime_verified = False

    db_path = root / "source" / "data" / "bloghub.db"
    if db_path.exists() and db_path.is_file():
        raw = db_path.read_bytes()
        snap = BlogHubSnapshotStatus(
            db_path=str(db_path),
            exists=True,
            sha256=sha256_hex(raw),
            size_bytes=len(raw),
        )
    else:
        snap = BlogHubSnapshotStatus(db_path=str(db_path), exists=False, sha256=None, size_bytes=0)

    # Static config checks are separate from runtime_containment_verified
    containment_ok = compose_loopback and compose_internal and not kill_active
    return LabContainmentStatus(
        lab_id="bloghub-lab-01",
        target_url="http://127.0.0.1:5001",
        reserved_api_port=8000,
        compose_loopback_bound=compose_loopback,
        compose_internal_network=compose_internal,
        docker_available=docker_available,
        runtime_containment_verified=runtime_verified,
        kill_switch_active=kill_active,
        snapshot=snap,
        containment_ok=containment_ok,
    )

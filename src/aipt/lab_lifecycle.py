"""Operator-controlled BlogHub lab status, snapshot verification, and containment checks.

Does NOT execute Docker commands from AI models; verifies compose hardening,
seeded SQLite snapshot SHA-256, and loopback-only binding.
"""

from __future__ import annotations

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
    kill_switch_active: bool
    snapshot: BlogHubSnapshotStatus
    containment_ok: bool


def inspect_bloghub_lab(
    lab_root: Path = Path("bloghub-lab-master"),
) -> LabContainmentStatus:
    """Inspect BlogHub compose containment and seeded SQLite snapshot state (read-only)."""
    policy = LabScopePolicy()
    kill_active = False
    try:
        policy.check_kill_switch()
    except Exception:
        kill_active = True

    compose_path = lab_root / "source" / "docker-compose.yml"
    compose_loopback = False
    compose_internal = False
    if compose_path.exists():
        text = compose_path.read_text(encoding="utf-8")
        compose_loopback = "127.0.0.1:5001:5000" in text
        compose_internal = "internal: true" in text

    db_path = lab_root / "source" / "data" / "bloghub.db"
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

    containment_ok = compose_loopback and compose_internal and not kill_active
    return LabContainmentStatus(
        lab_id="bloghub-lab-01",
        target_url="http://127.0.0.1:5001",
        reserved_api_port=8000,
        compose_loopback_bound=compose_loopback,
        compose_internal_network=compose_internal,
        kill_switch_active=kill_active,
        snapshot=snap,
        containment_ok=containment_ok,
    )

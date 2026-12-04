"""BlogHub-only laboratory isolation, strict URL validation, and kill-switch enforcement."""

from __future__ import annotations

import ipaddress
import os
from dataclasses import dataclass, field
from urllib.parse import urlparse


class ScopeViolationError(PermissionError, ValueError):
    """Raised when a target, host, or URL violates BlogHub-only laboratory boundaries."""


class KillSwitchEngagedError(RuntimeError):
    """Raised when AIPT_KILL_SWITCH=1 is active."""


def validate_loopback_url(url: str, *, allowed_ports: set[int] | None = None) -> str:
    """Validate URL using parsed exact host matching (127.0.0.1 or localhost only).

    Rejects userinfo (@), non-http(s) schemes, external hosts (e.g. 127.0.0.1.evil.com),
    and unapproved ports.
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ScopeViolationError(f"Unsupported URL scheme: {parsed.scheme!r}")
    if parsed.username or parsed.password:
        raise ScopeViolationError("URL userinfo credentials are forbidden")
    if parsed.hostname not in {"127.0.0.1", "localhost"}:
        raise ScopeViolationError(f"External endpoint blocked (must be exact loopback): {url!r}")
    if allowed_ports is not None and parsed.port not in allowed_ports:
        raise ScopeViolationError(f"Port {parsed.port!r} not in allowed loopback ports {sorted(allowed_ports)}")
    return url.rstrip("/")


@dataclass
class LabScopePolicy:
    """Strict allowlist locking AIPT-RF to BlogHub on isolated loopback/host-only network."""

    allowed_target_aliases: set[str] = field(default_factory=lambda: {"bloghub-lab-01", "bloghub"})
    allowed_cidrs: tuple[str, ...] = ("127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")

    def check_kill_switch(self) -> None:
        if os.environ.get("AIPT_KILL_SWITCH", "0").strip() == "1":
            raise KillSwitchEngagedError("AIPT_KILL_SWITCH=1 engaged: all lab/model operations halted.")

    def check_ip_isolated(self, ip_or_host: str) -> None:
        self.check_kill_switch()
        if ip_or_host in {"localhost", "127.0.0.1"}:
            return
        try:
            addr = ipaddress.ip_address(ip_or_host)
        except ValueError as exc:
            raise ScopeViolationError(f"Non-IP external hostname blocked: {ip_or_host!r}") from exc
        nets = [ipaddress.ip_network(c) for c in self.allowed_cidrs]
        if not any(addr in n for n in nets):
            raise ScopeViolationError(f"External/public IP {ip_or_host!r} is outside isolated lab CIDRs")

    def check_target_alias(self, alias: str, *, allow_synthetic: bool = True) -> None:
        self.check_kill_switch()
        norm = alias.strip().lower()
        if norm in self.allowed_target_aliases:
            return
        if allow_synthetic and norm.startswith("bloghub"):
            return
        raise ScopeViolationError(
            f"Target alias {alias!r} is out of scope; BlogHub ({sorted(self.allowed_target_aliases)}) is the sole authorised target."
        )

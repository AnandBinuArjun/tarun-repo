"""Laboratory isolation, allowlist scope checks, and kill-switch enforcement."""

from __future__ import annotations

import ipaddress
import os
from dataclasses import dataclass, field


class ScopeViolationError(PermissionError):
    """Raised when a target or host violates isolated laboratory boundaries."""


class KillSwitchEngagedError(RuntimeError):
    """Raised when AIPT_KILL_SWITCH=1 is active."""


@dataclass
class LabScopePolicy:
    """Explicit allowlist for isolated host-only laboratory targets."""

    allowed_target_aliases: set[str] = field(
        default_factory=lambda: {"dvwa-lab-01", "juiceshop-lab-01", "webgoat-lab-01", "metasploitable2-lab-01"}
    )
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
        if allow_synthetic and (alias.endswith("-01") or "lab" in alias.lower()):
            return
        if alias not in self.allowed_target_aliases:
            raise ScopeViolationError(f"Target alias {alias!r} is not in LabScopePolicy.allowed_target_aliases")

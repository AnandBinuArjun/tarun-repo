"""Fail-closed role-based access control using constant-time SHA-256 digest comparison.

No hardcoded fallback tokens are accepted.
Ground truth access is strictly restricted to reviewer and evaluator roles.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from enum import Enum

from fastapi import Header, HTTPException, status

FORBIDDEN_WEAK_TOKENS = {
    "",
    "local-analyst-token-change-me",
    "local-reviewer-token-change-me",
    "local-evaluator-token-change-me",
    "changeme",
}


class Role(str, Enum):
    ANALYST = "analyst"
    REVIEWER = "reviewer"
    EVALUATOR = "evaluator"


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _configured_role_digests() -> list[tuple[str, Role]]:
    env_map = [
        ("AIPT_ANALYST_TOKEN", Role.ANALYST),
        ("AIPT_REVIEWER_TOKEN", Role.REVIEWER),
        ("AIPT_EVALUATOR_TOKEN", Role.EVALUATOR),
    ]
    pairs: list[tuple[str, Role]] = []
    for env_key, role in env_map:
        val = os.environ.get(env_key, "").strip()
        if val and val not in FORBIDDEN_WEAK_TOKENS:
            pairs.append((_digest(val), role))
    return pairs


def get_current_role(authorization: str | None = Header(default=None)) -> Role:
    """Resolve role from Bearer token; fails closed if env tokens are absent or invalid."""
    configured = _configured_role_digests()
    if not configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication not configured: set AIPT_*_TOKEN environment variables",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing or invalid Bearer token",
        )
    token = authorization.removeprefix("Bearer ").strip()
    if token in FORBIDDEN_WEAK_TOKENS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Weak/default token rejected")

    presented_digest = _digest(token)
    matched_role: Role | None = None
    for expected_digest, role in configured:
        if hmac.compare_digest(presented_digest, expected_digest):
            matched_role = role
    if matched_role is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid role token")
    return matched_role


def require_roles(*allowed: Role):
    """Dependency factory enforcing role membership."""

    def _checker(authorization: str | None = Header(default=None)) -> Role:
        role = get_current_role(authorization)
        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {role.value!r} is not permitted for this operation",
            )
        return role

    return _checker

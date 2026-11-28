"""Role-based access control separating analyst, reviewer, and evaluator roles.

Ground truth access is strictly restricted to reviewer and evaluator roles.
"""

from __future__ import annotations

import os
from enum import Enum

from fastapi import Header, HTTPException, status


class Role(str, Enum):
    ANALYST = "analyst"
    REVIEWER = "reviewer"
    EVALUATOR = "evaluator"


def _token_map() -> dict[str, Role]:
    return {
        os.environ.get("AIPT_ANALYST_TOKEN", "local-analyst-token-change-me"): Role.ANALYST,
        os.environ.get("AIPT_REVIEWER_TOKEN", "local-reviewer-token-change-me"): Role.REVIEWER,
        os.environ.get("AIPT_EVALUATOR_TOKEN", "local-evaluator-token-change-me"): Role.EVALUATOR,
    }


def get_current_role(authorization: str | None = Header(default=None)) -> Role:
    """Resolve role from Bearer token; defaults to 403 if invalid or missing."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing or invalid Bearer token",
        )
    token = authorization.removeprefix("Bearer ").strip()
    role = _token_map().get(token)
    if role is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid role token")
    return role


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

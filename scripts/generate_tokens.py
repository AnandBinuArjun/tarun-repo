"""Generate cryptographically random local role tokens for .env."""

from __future__ import annotations

import secrets


def main() -> None:
    print(f"AIPT_ANALYST_TOKEN={secrets.token_urlsafe(32)}")
    print(f"AIPT_REVIEWER_TOKEN={secrets.token_urlsafe(32)}")
    print(f"AIPT_EVALUATOR_TOKEN={secrets.token_urlsafe(32)}")


if __name__ == "__main__":
    main()

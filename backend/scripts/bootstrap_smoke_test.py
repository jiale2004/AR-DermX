"""
Smoke test: HTTP health endpoints plus database sysadmin bootstrap row.

::

    python backend/scripts/bootstrap_smoke_test.py --base-url http://localhost:8000

Requires DATABASE_URL (or backend/.env) to match the running API so the DB
check uses the same database as the server.
"""

from __future__ import annotations

import argparse
import sys

from runtime_path import ensure_backend_runtime

ensure_backend_runtime()

from connectivity_check import ConnectivityChecker, EndpointResult
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db.models import User
from app.db.session import SessionLocal


def _check_sysadmin_seed() -> EndpointResult:
    """Confirm startup init created the default system administrator."""
    name = "Sysadmin seed (DB)"
    session = SessionLocal()
    try:
        user = session.scalar(select(User).where(User.id == "sysadmin"))
        if user is None:
            return EndpointResult(
                name=name,
                url="(database)",
                ok=False,
                detail="No row with id='sysadmin' — run API once so init_db runs",
            )
        if not user.is_sysadmin:
            return EndpointResult(
                name=name,
                url="(database)",
                ok=False,
                detail="sysadmin exists but is_sysadmin is False",
            )
        if user.email != "example@email.com":
            return EndpointResult(
                name=name,
                url="(database)",
                ok=False,
                detail=f"Unexpected email: {user.email!r}",
            )
        return EndpointResult(name=name, url="(database)", ok=True, detail="PASS")
    except SQLAlchemyError as exc:
        return EndpointResult(
            name=name,
            url="(database)",
            ok=False,
            detail=f"DB error: {exc}",
        )
    finally:
        session.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="HTTP health checks + sysadmin bootstrap verification",
    )
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL for the FastAPI service",
    )
    parser.add_argument(
        "--skip-db-user",
        action="store_true",
        help="Only run HTTP checks (skip sysadmin row verification)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    checker = ConnectivityChecker(base_url=args.base_url)
    results = checker.collect_results()
    if not args.skip_db_user:
        results.append(_check_sysadmin_seed())
    ConnectivityChecker._print_report(results)
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())

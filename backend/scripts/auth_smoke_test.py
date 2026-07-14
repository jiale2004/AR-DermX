"""
Auth smoke test: exercises /auth/login and /auth/me against the running API.

Run (after `uvicorn main:app --reload` is serving on the given base URL)::

    python backend/scripts/auth_smoke_test.py --base-url http://localhost:8000

Exits 0 on success, 1 on any failure. No DB access — purely HTTP.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Any, Optional
from urllib import error, request

DEFAULT_USER_ID = "sysadmin"
DEFAULT_PASSWORD = "123"
DEFAULT_EMAIL = "example@email.com"


@dataclass(frozen=True)
class CheckResult:
    name: str
    ok: bool
    detail: str


class AuthSmokeTester:
    """Runs the end-to-end password-login and bearer-token checks."""

    def __init__(self, base_url: str, user_id: str, password: str, expected_email: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._user_id = user_id
        self._password = password
        self._expected_email = expected_email

    def run(self) -> int:
        token: Optional[str] = None
        login_result, token = self._check_login()
        results = [login_result]

        if token is not None:
            results.append(self._check_me(token))
            results.append(self._check_me_requires_auth())
            results.append(self._check_login_rejects_bad_password())

        self._print_report(results)
        return 0 if all(r.ok for r in results) else 1

    def _check_login(self) -> tuple[CheckResult, Optional[str]]:
        url = f"{self._base_url}/api/v1/auth/login"
        status, body = self._post_json(
            url,
            {"user_id": self._user_id, "password": self._password},
        )
        if status != 200:
            return CheckResult(
                name="Login (valid credentials)",
                ok=False,
                detail=f"Expected HTTP 200, got {status}: {body}",
            ), None
        payload = self._parse_json(body)
        token = payload.get("access_token") if isinstance(payload, dict) else None
        returned_user_id = payload.get("user_id") if isinstance(payload, dict) else None
        is_sysadmin = payload.get("is_sysadmin") if isinstance(payload, dict) else None
        if not token or returned_user_id != self._user_id or is_sysadmin is not True:
            return CheckResult(
                name="Login (valid credentials)",
                ok=False,
                detail=f"Unexpected login payload: {payload!r}",
            ), None
        return CheckResult(
            name="Login (valid credentials)",
            ok=True,
            detail=f"PASS — issued JWT for user_id={returned_user_id}",
        ), token

    def _check_me(self, token: str) -> CheckResult:
        url = f"{self._base_url}/api/v1/auth/me"
        status, body = self._get(url, token=token)
        if status != 200:
            return CheckResult(
                name="GET /auth/me (valid token)",
                ok=False,
                detail=f"Expected HTTP 200, got {status}: {body}",
            )
        payload = self._parse_json(body)
        if (
            not isinstance(payload, dict)
            or payload.get("id") != self._user_id
            or payload.get("email") != self._expected_email
        ):
            return CheckResult(
                name="GET /auth/me (valid token)",
                ok=False,
                detail=f"Unexpected body: {payload!r}",
            )
        return CheckResult(
            name="GET /auth/me (valid token)",
            ok=True,
            detail=f"PASS — id={payload.get('id')} is_sysadmin={payload.get('is_sysadmin')}",
        )

    def _check_me_requires_auth(self) -> CheckResult:
        url = f"{self._base_url}/api/v1/auth/me"
        status, _ = self._get(url, token=None)
        if status != 401:
            return CheckResult(
                name="GET /auth/me (no token)",
                ok=False,
                detail=f"Expected HTTP 401, got {status}",
            )
        return CheckResult(
            name="GET /auth/me (no token)",
            ok=True,
            detail="PASS — unauthenticated request rejected",
        )

    def _check_login_rejects_bad_password(self) -> CheckResult:
        url = f"{self._base_url}/api/v1/auth/login"
        status, _ = self._post_json(
            url,
            {"user_id": self._user_id, "password": f"{self._password}-WRONG"},
        )
        if status != 401:
            return CheckResult(
                name="Login (wrong password)",
                ok=False,
                detail=f"Expected HTTP 401, got {status}",
            )
        return CheckResult(
            name="Login (wrong password)",
            ok=True,
            detail="PASS — invalid credentials rejected",
        )

    # ------- HTTP helpers (stdlib only) -------

    @staticmethod
    def _parse_json(body: str) -> Any:
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return None

    @staticmethod
    def _post_json(url: str, payload: dict) -> tuple[int, str]:
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(
            url,
            data=data,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        return AuthSmokeTester._send(req)

    @staticmethod
    def _get(url: str, token: Optional[str]) -> tuple[int, str]:
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = request.Request(url, method="GET", headers=headers)
        return AuthSmokeTester._send(req)

    @staticmethod
    def _send(req: request.Request) -> tuple[int, str]:
        try:
            with request.urlopen(req, timeout=10) as response:
                return response.getcode(), response.read().decode("utf-8")
        except error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", errors="replace")
        except error.URLError as exc:
            return 0, f"URLError: {exc.reason}"

    @staticmethod
    def _print_report(results: list[CheckResult]) -> None:
        print("AR-DermX auth smoke test")
        for result in results:
            tag = "PASS" if result.ok else "FAIL"
            print(f"- [{tag}] {result.name}: {result.detail}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate AR-DermX auth endpoints")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL for the FastAPI service",
    )
    parser.add_argument(
        "--user-id",
        default=DEFAULT_USER_ID,
        help=f"Admin user_id (default: {DEFAULT_USER_ID})",
    )
    parser.add_argument(
        "--password",
        default=DEFAULT_PASSWORD,
        help="Admin password (default: 123 — sysadmin bootstrap)",
    )
    parser.add_argument(
        "--expected-email",
        default=DEFAULT_EMAIL,
        help=f"Expected email for /auth/me response (default: {DEFAULT_EMAIL})",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    tester = AuthSmokeTester(
        base_url=args.base_url,
        user_id=args.user_id,
        password=args.password,
        expected_email=args.expected_email,
    )
    return tester.run()


if __name__ == "__main__":
    sys.exit(main())

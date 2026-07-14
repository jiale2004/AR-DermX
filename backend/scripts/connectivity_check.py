"""
Connectivity smoke test for AR-DermX API and database health endpoints.

Usage::

    python backend/scripts/connectivity_check.py --base-url http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Any
from urllib import error, request


@dataclass(frozen=True)
class EndpointResult:
    name: str
    url: str
    ok: bool
    detail: str


class ConnectivityChecker:
    """Runs endpoint checks and enforces expected status/body fields."""

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def collect_results(self) -> list[EndpointResult]:
        """Run all HTTP checks without printing."""
        return [
            self._check_liveness(),
            self._check_database_health(),
        ]

    def run(self) -> int:
        results = self.collect_results()
        self._print_report(results)
        return 0 if all(result.ok for result in results) else 1

    def _check_liveness(self) -> EndpointResult:
        url = f"{self._base_url}/api/v1/health"
        expected = {"status": "ok"}
        return self._check_json_endpoint(
            name="Liveness",
            url=url,
            expected_status=200,
            required_fields=expected,
        )

    def _check_database_health(self) -> EndpointResult:
        url = f"{self._base_url}/api/v1/health/db"
        expected = {"status": "ok", "database": "reachable"}
        return self._check_json_endpoint(
            name="Database Health",
            url=url,
            expected_status=200,
            required_fields=expected,
        )

    def _check_json_endpoint(
        self,
        name: str,
        url: str,
        expected_status: int,
        required_fields: dict[str, str],
    ) -> EndpointResult:
        try:
            with request.urlopen(url, timeout=10) as response:
                status = response.getcode()
                body = response.read().decode("utf-8")
        except error.HTTPError as exc:
            return EndpointResult(
                name=name,
                url=url,
                ok=False,
                detail=f"HTTP {exc.code}: {exc.reason}",
            )
        except error.URLError as exc:
            return EndpointResult(
                name=name,
                url=url,
                ok=False,
                detail=f"Connection error: {exc.reason}",
            )

        if status != expected_status:
            return EndpointResult(
                name=name,
                url=url,
                ok=False,
                detail=f"Expected HTTP {expected_status}, got {status}",
            )

        try:
            payload: Any = json.loads(body)
        except json.JSONDecodeError:
            return EndpointResult(
                name=name,
                url=url,
                ok=False,
                detail="Response is not valid JSON",
            )

        for key, expected_value in required_fields.items():
            actual_value = payload.get(key)
            if actual_value != expected_value:
                return EndpointResult(
                    name=name,
                    url=url,
                    ok=False,
                    detail=f"Expected {key}={expected_value!r}, got {actual_value!r}",
                )

        return EndpointResult(name=name, url=url, ok=True, detail="PASS")

    @staticmethod
    def _print_report(results: list[EndpointResult]) -> None:
        print("AR-DermX connectivity report")
        for result in results:
            status = "PASS" if result.ok else "FAIL"
            print(f"- [{status}] {result.name}: {result.url} -> {result.detail}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate AR-DermX connectivity")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL for the FastAPI service",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    checker = ConnectivityChecker(base_url=args.base_url)
    return checker.run()


if __name__ == "__main__":
    sys.exit(main())

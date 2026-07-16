"""Deterministic unit tests for sliding-window scan rate limiting."""

from __future__ import annotations

import unittest

from fastapi import HTTPException

from app.services.request_rate_limiter import SlidingWindowRateLimiter


class MutableClock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now


class SlidingWindowRateLimiterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = MutableClock()
        self.limiter = SlidingWindowRateLimiter(clock=self.clock)

    def enforce(self, *, scope: str = "static") -> None:
        self.limiter.enforce(
            client_key="client-a",
            scope=scope,
            request_limit=2,
            window_seconds=60,
        )

    def test_limit_returns_retry_after_without_affecting_other_scope(self) -> None:
        self.enforce()
        self.enforce()

        with self.assertRaises(HTTPException) as captured:
            self.enforce()

        self.assertEqual(captured.exception.status_code, 429)
        self.assertEqual(captured.exception.headers, {"Retry-After": "60"})
        self.enforce(scope="live")

    def test_request_is_allowed_after_window_expires(self) -> None:
        self.enforce()
        self.enforce()
        self.clock.now += 60.0

        self.enforce()


if __name__ == "__main__":
    unittest.main()

"""Thread-safe in-process sliding-window request limiting."""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from collections.abc import Callable

from fastapi import HTTPException, status


class SlidingWindowRateLimiter:
    """Limit requests per client and scope within a rolling time window."""

    _CLEANUP_INTERVAL = 256

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._buckets: dict[tuple[str, str], deque[float]] = {}
        self._lock = threading.Lock()
        self._request_count = 0

    def enforce(
        self,
        *,
        client_key: str,
        scope: str,
        request_limit: int,
        window_seconds: int,
    ) -> None:
        """Record an allowed request or raise HTTP 429 with retry guidance."""
        now = self._clock()
        cutoff = now - window_seconds
        key = (scope, client_key)

        with self._lock:
            bucket = self._buckets.setdefault(key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= request_limit:
                retry_after = max(1, math.ceil(window_seconds - (now - bucket[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many scan requests. Please retry later.",
                    headers={"Retry-After": str(retry_after)},
                )

            bucket.append(now)
            self._request_count += 1
            if self._request_count % self._CLEANUP_INTERVAL == 0:
                self._remove_stale_buckets(cutoff)

    def reset(self) -> None:
        """Clear counters; intended for deterministic tests and local recovery."""
        with self._lock:
            self._buckets.clear()
            self._request_count = 0

    def _remove_stale_buckets(self, cutoff: float) -> None:
        stale_keys = [
            key
            for key, bucket in self._buckets.items()
            if not bucket or bucket[-1] <= cutoff
        ]
        for key in stale_keys:
            self._buckets.pop(key, None)

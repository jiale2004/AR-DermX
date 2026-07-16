"""Transport-level tests for chunked scan request limits."""

from __future__ import annotations

import asyncio
import unittest
from collections import deque

from starlette.types import Message, Receive, Scope, Send

from app.core.request_body_limit import ScanRequestProtectionMiddleware


class ScanRequestProtectionMiddlewareTests(unittest.TestCase):
    def test_chunked_raw_body_is_rejected_after_crossing_limit(self) -> None:
        incoming: deque[Message] = deque(
            [
                {
                    "type": "http.request",
                    "body": b"a" * 700,
                    "more_body": True,
                },
                {
                    "type": "http.request",
                    "body": b"b" * 400,
                    "more_body": False,
                },
            ]
        )
        outgoing: list[Message] = []

        async def receive() -> Message:
            return incoming.popleft()

        async def send(message: Message) -> None:
            outgoing.append(message)

        async def consume_body(scope: Scope, receive: Receive, send: Send) -> None:
            while True:
                message = await receive()
                if not message.get("more_body", False):
                    break
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        middleware = ScanRequestProtectionMiddleware(
            consume_body,
            api_v1_prefix="/api/v1",
            max_upload_bytes=1024,
        )
        scope: Scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": "/api/v1/scans/verify-raw",
            "raw_path": b"/api/v1/scans/verify-raw",
            "query_string": b"",
            "headers": [],
            "client": ("127.0.0.1", 50000),
            "server": ("127.0.0.1", 8000),
        }

        asyncio.run(middleware(scope, receive, send))

        self.assertEqual(outgoing[0]["type"], "http.response.start")
        self.assertEqual(outgoing[0]["status"], 413)


if __name__ == "__main__":
    unittest.main()

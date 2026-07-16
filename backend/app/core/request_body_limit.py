"""ASGI guard that caps scan request bodies before endpoint processing."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import HTTPException
from starlette.responses import JSONResponse
from starlette.types import Message, Receive, Scope, Send

from app.services.request_rate_limiter import SlidingWindowRateLimiter

_MULTIPART_OVERHEAD_BYTES = 64 * 1024


class _RequestBodyTooLarge(Exception):
    pass


class ScanRequestProtectionMiddleware:
    """Rate-limit scan routes and cap image bodies before request parsing."""

    def __init__(
        self,
        app: Callable[[Scope, Receive, Send], Awaitable[None]],
        *,
        api_v1_prefix: str,
        max_upload_bytes: int,
        rate_limiter: SlidingWindowRateLimiter | None = None,
        rate_limit_window_seconds: int = 60,
        static_rate_limit_requests: int = 10,
        live_rate_limit_requests: int = 60,
        live_session_rate_limit_requests: int = 10,
    ) -> None:
        self._app = app
        self._multipart_path = f"{api_v1_prefix}/scans/verify"
        self._raw_path = f"{api_v1_prefix}/scans/verify-raw"
        self._live_session_path = f"{api_v1_prefix}/scans/live-session"
        self._max_upload_bytes = max_upload_bytes
        self._rate_limiter = rate_limiter or SlidingWindowRateLimiter()
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._static_rate_limit_requests = static_rate_limit_requests
        self._live_rate_limit_requests = live_rate_limit_requests
        self._live_session_rate_limit_requests = live_session_rate_limit_requests

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("method") != "POST":
            await self._app(scope, receive, send)
            return

        path = str(scope.get("path", ""))
        protected_paths = {
            self._multipart_path,
            self._raw_path,
            self._live_session_path,
        }
        if path not in protected_paths:
            await self._app(scope, receive, send)
            return

        try:
            self._enforce_rate_limit(scope, path)
        except HTTPException as exc:
            response = JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
                headers=exc.headers,
            )
            await response(scope, receive, send)
            return

        if path == self._live_session_path:
            await self._app(scope, receive, send)
            return

        request_limit = self._max_upload_bytes
        if path == self._multipart_path:
            request_limit += _MULTIPART_OVERHEAD_BYTES

        content_length = self._content_length(scope)
        if content_length is not None and content_length > request_limit:
            await self._send_too_large(scope, receive, send)
            return

        consumed = 0
        response_started = False

        async def limited_receive() -> Message:
            nonlocal consumed
            message = await receive()
            if message["type"] == "http.request":
                consumed += len(message.get("body", b""))
                if consumed > request_limit:
                    raise _RequestBodyTooLarge
            return message

        async def tracking_send(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self._app(scope, limited_receive, tracking_send)
        except _RequestBodyTooLarge:
            if response_started:
                raise
            await self._send_too_large(scope, receive, send)

    async def _send_too_large(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        response = JSONResponse(
            status_code=413,
            content={
                "detail": (
                    "Scan request exceeds the configured upload transport limit."
                )
            },
        )
        await response(scope, receive, send)

    @staticmethod
    def _content_length(scope: Scope) -> int | None:
        for name, value in scope.get("headers", []):
            if name.lower() != b"content-length":
                continue
            try:
                return int(value)
            except ValueError:
                return None
        return None

    def _enforce_rate_limit(self, scope: Scope, path: str) -> None:
        if path == self._live_session_path:
            rate_scope = "scan-live-session"
            request_limit = self._live_session_rate_limit_requests
        elif self._is_live_poll(scope):
            rate_scope = "scan-live-poll"
            request_limit = self._live_rate_limit_requests
        else:
            rate_scope = "scan-static"
            request_limit = self._static_rate_limit_requests

        client = scope.get("client")
        client_key = str(client[0]) if client else "unknown"
        self._rate_limiter.enforce(
            client_key=client_key,
            scope=rate_scope,
            request_limit=request_limit,
            window_seconds=self._rate_limit_window_seconds,
        )

    @staticmethod
    def _is_live_poll(scope: Scope) -> bool:
        for name, value in scope.get("headers", []):
            if name.lower() == b"x-live-scan-poll":
                return value.strip().lower() in {b"1", b"true", b"yes"}
        return False

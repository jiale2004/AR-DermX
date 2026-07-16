"""
FastAPI application entry point. Public OpenAPI UIs (Swagger, ReDoc) are
disabled; use project documentation or private tooling for contract review.
"""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.api.dependencies import get_scan_rate_limiter
from app.api.v1 import router as v1_router
from app.core.config import get_settings
from app.core.error_logger import DailyErrorLogger
from app.core.request_body_limit import ScanRequestProtectionMiddleware
from app.db.init_db import run_startup_db_init
from app.services.model_lifecycle_service import ModelLifecycleService


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
    run_startup_db_init()
    model_lifecycle: ModelLifecycleService = application.state.model_lifecycle
    await asyncio.to_thread(model_lifecycle.startup)
    yield
    # Shutdown: close resources


def create_app(
    model_lifecycle: ModelLifecycleService | None = None,
) -> FastAPI:
    settings = get_settings()
    logs_root = Path(__file__).resolve().parents[1] / "error_logs"
    error_logger = DailyErrorLogger(logs_root)
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )
    application.state.model_lifecycle = (
        model_lifecycle or ModelLifecycleService(settings=settings)
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_origin_regex=settings.effective_cors_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.add_middleware(
        ScanRequestProtectionMiddleware,
        api_v1_prefix=settings.api_v1_prefix,
        max_upload_bytes=settings.max_scan_upload_bytes,
        rate_limiter=get_scan_rate_limiter(),
        rate_limit_window_seconds=settings.scan_rate_limit_window_seconds,
        static_rate_limit_requests=settings.scan_static_rate_limit_requests,
        live_rate_limit_requests=settings.scan_live_rate_limit_requests,
        live_session_rate_limit_requests=(
            settings.scan_live_session_rate_limit_requests
        ),
    )
    application.include_router(v1_router, prefix=settings.api_v1_prefix)

    @application.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        error_logger.log_json_full_error(
            title=(
                f"HTTPException {exc.status_code} at {request.method} "
                f"{request.url.path}: {exc.detail}"
            ),
            payload={
                "status_code": exc.status_code,
                "method": request.method,
                "path": request.url.path,
                "detail": exc.detail,
            },
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=exc.headers,
        )

    @application.exception_handler(RequestValidationError)
    async def request_validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        error_logger.log_json_full_error(
            title=f"RequestValidationError at {request.method} {request.url.path}",
            payload={
                "method": request.method,
                "path": request.url.path,
                "errors": exc.errors(),
            },
        )
        return JSONResponse(status_code=422, content={"detail": exc.errors()})

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        title = f"Unhandled exception at {request.method} {request.url.path}"
        error_logger.log_exception(title=title, exc=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    return application


app = create_app()

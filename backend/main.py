"""
FastAPI application entry point. Public OpenAPI UIs (Swagger, ReDoc) are
disabled; use project documentation or private tooling for contract review.
"""

import logging
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.api.v1 import router as v1_router
from app.api.v1.scan import preload_scan_model
from app.core.config import get_settings
from app.core.error_logger import DailyErrorLogger
from app.db.init_db import run_startup_db_init


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    run_startup_db_init()
    settings = get_settings()
    if settings.preload_scan_model_at_startup:
        thread = threading.Thread(
            target=preload_scan_model,
            name="scan-model-preload",
            daemon=True,
        )
        thread.start()
        logger.info("Scan model preload started in background.")
    yield
    # Shutdown: close resources


def create_app() -> FastAPI:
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
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_origin_regex=settings.effective_cors_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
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
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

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

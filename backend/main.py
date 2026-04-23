"""
AR-DermX — Capstone API (Supervisor: Ms. Lim Woan Ning)

FastAPI application entry point. Public OpenAPI UIs (Swagger, ReDoc) are
disabled; use project documentation or private tooling for contract review.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api.v1 import router as v1_router
from app.core.config import get_settings
from app.db.init_db import run_startup_db_init


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    run_startup_db_init()
    yield
    # Shutdown: close resources


def create_app() -> FastAPI:
    settings = get_settings()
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
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(v1_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()

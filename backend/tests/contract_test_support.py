"""Reusable fakes and application factories for API contract tests."""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_scan_verification_service
from app.api.v1 import auth, scan
from app.core.config import Settings, get_settings
from app.core.request_body_limit import ScanRequestProtectionMiddleware
from app.db.base import Base
from app.db.session import get_db
from app.schemas.scan import HeatmapSummary, PredictionItem, ScanVerifyResponse
from app.services.request_rate_limiter import SlidingWindowRateLimiter


class ContractTestDatabase:
    """Own an isolated in-memory database for one test case."""

    def __init__(self) -> None:
        self.engine = create_engine(
            "sqlite+pysqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
        )

    def dependency(self) -> Generator[Session, None, None]:
        session = self.session_factory()
        try:
            yield session
        finally:
            session.close()

    def close(self) -> None:
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()


@dataclass
class VerifyCall:
    image_bytes: bytes
    filename: str
    content_type: str | None
    body_part: str | None
    live_poll: bool


class FakeScanVerificationService:
    """Deterministic model-free scan service that records router inputs."""

    def __init__(self) -> None:
        self.calls: list[VerifyCall] = []

    def verify_upload(
        self,
        image_bytes: bytes,
        filename: str,
        content_type: str | None,
        body_part: str | None,
        *,
        live_poll: bool = False,
    ) -> ScanVerifyResponse:
        self.calls.append(
            VerifyCall(
                image_bytes=image_bytes,
                filename=filename,
                content_type=content_type,
                body_part=body_part,
                live_poll=live_poll,
            )
        )
        return ScanVerifyResponse(
            status="ok",
            filename=filename,
            predicted_label="Healthy",
            confidence=91.23456,
            raw_confidence=91.23456,
            model_ready=True,
            preprocessing="contract-test preprocessing",
            body_part=body_part or "unspecified",
            anatomical_prior_applied=body_part is not None,
            raw_predicted_label="Healthy",
            low_confidence=False,
            disease_code="healthy",
            triage_level="green",
            clinical_advice="Continue routine monitoring.",
            top_predictions=[PredictionItem(label="Healthy", confidence=91.23456)],
            heatmap_summary=HeatmapSummary(
                shape=[224, 224],
                min_value=0.0,
                max_value=1.0,
                mean_value=0.25,
            ),
            gradcam_image_base64="dGVzdA==",
        )


def create_auth_test_app(database: ContractTestDatabase) -> FastAPI:
    app = FastAPI()
    app.include_router(auth.router, prefix="/api/v1")
    app.dependency_overrides[get_db] = database.dependency
    return app


def create_scan_test_app(
    database: ContractTestDatabase,
    scan_service: FakeScanVerificationService,
    *,
    max_upload_bytes: int = 1024,
    static_rate_limit: int = 2,
    live_rate_limit: int = 3,
    live_session_rate_limit: int = 2,
) -> FastAPI:
    settings = Settings(
        _env_file=None,
        secret_key="contract-test-secret-key-at-least-32-bytes",
        database_url="sqlite+pysqlite:///:memory:",
        max_scan_upload_bytes=max_upload_bytes,
        scan_rate_limit_window_seconds=60,
        scan_static_rate_limit_requests=static_rate_limit,
        scan_live_rate_limit_requests=live_rate_limit,
        scan_live_session_rate_limit_requests=live_session_rate_limit,
    )
    rate_limiter = SlidingWindowRateLimiter()
    app = FastAPI()
    app.add_middleware(
        ScanRequestProtectionMiddleware,
        api_v1_prefix="/api/v1",
        max_upload_bytes=max_upload_bytes,
        rate_limiter=rate_limiter,
        rate_limit_window_seconds=60,
        static_rate_limit_requests=static_rate_limit,
        live_rate_limit_requests=live_rate_limit,
        live_session_rate_limit_requests=live_session_rate_limit,
    )
    app.include_router(scan.router, prefix="/api/v1")
    app.dependency_overrides[get_db] = database.dependency
    app.dependency_overrides[get_scan_verification_service] = lambda: scan_service
    app.dependency_overrides[get_settings] = lambda: settings
    return app

"""FastAPI dependencies for application-owned shared services."""

from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi import Depends, HTTPException, Request, status

from app.services.model_lifecycle_service import ModelLifecycleService
from app.services.request_rate_limiter import SlidingWindowRateLimiter

if TYPE_CHECKING:
    from app.services.scan_verification_service import ScanVerificationService

_scan_rate_limiter = SlidingWindowRateLimiter()


def get_model_lifecycle(request: Request) -> ModelLifecycleService:
    """Resolve the lifecycle service installed by the application factory."""
    lifecycle = getattr(request.app.state, "model_lifecycle", None)
    if not isinstance(lifecycle, ModelLifecycleService):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model lifecycle service is unavailable.",
        )
    return lifecycle


def get_scan_verification_service(
    lifecycle: ModelLifecycleService = Depends(get_model_lifecycle),
) -> ScanVerificationService:
    """Resolve the shared scan service owned by the application lifecycle."""
    return lifecycle.scan_service


def get_scan_rate_limiter() -> SlidingWindowRateLimiter:
    """Resolve the process-local scan request limiter."""
    return _scan_rate_limiter

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies import get_model_lifecycle
from app.core.config import get_settings
from app.db.session import get_db
from app.schemas.health import ModelReadinessResponse
from app.services.model_lifecycle_service import ModelLifecycleService

router = APIRouter()


@router.get("/health", summary="Liveness check")
def health() -> dict[str, str]:
    s = get_settings()
    return {"status": "ok", "app": s.app_name, "version": s.app_version}


@router.get(
    "/health/ready",
    response_model=ModelReadinessResponse,
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": ModelReadinessResponse,
            "description": "Required classifier is unavailable.",
        }
    },
    summary="Shared model readiness check",
)
def health_ready(
    response: Response,
    lifecycle: ModelLifecycleService = Depends(get_model_lifecycle),
) -> ModelReadinessResponse:
    snapshot = lifecycle.readiness()
    if not snapshot.classifier_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return snapshot


@router.get("/health/db", summary="Database connectivity check")
def health_db(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "reachable"}
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "error", "database": "unreachable"},
        )

from app.core.config import get_settings
from fastapi import APIRouter

router = APIRouter()


@router.get("/health", summary="Liveness check")
def health() -> dict[str, str]:
    s = get_settings()
    return {"status": "ok", "app": s.app_name, "version": s.app_version}

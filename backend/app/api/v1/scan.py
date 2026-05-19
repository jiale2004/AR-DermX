"""Scan verification endpoint: upload an image and receive inference output."""

from fastapi import APIRouter, File, UploadFile

from app.schemas.scan import ScanVerifyResponse
from app.services.scan_verification_service import ScanVerificationService

router = APIRouter(prefix="/scans", tags=["scans"])

_scan_service = ScanVerificationService()


def preload_scan_model() -> None:
    """Warm the classifier at application startup (see ``main.lifespan``)."""
    _scan_service.ensure_model_loaded()


@router.post(
    "/verify",
    response_model=ScanVerifyResponse,
    response_model_by_alias=True,
    summary="Verify an uploaded skin scan image and return prediction metadata",
)
async def verify_scan(image: UploadFile = File(...)) -> ScanVerifyResponse:
    return await _scan_service.verify_scan(image)


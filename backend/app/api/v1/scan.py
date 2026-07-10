"""Scan verification endpoint: upload an image and receive inference output."""

import asyncio

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.api.v1.auth import get_optional_current_user
from app.db.models import User
from app.db.session import get_db
from app.schemas.scan import (
    LiveSessionSaveRequest,
    LiveSessionSaveResponse,
    ScanVerifyResponse,
)
from app.services.scan_persistence_service import ScanPersistenceService
from app.services.scan_verification_service import ScanVerificationService

router = APIRouter(prefix="/scans", tags=["scans"])

_scan_service = ScanVerificationService()
_persistence_service = ScanPersistenceService()


def preload_scan_model() -> None:
    """
    Warm the classifier at application startup (see ``main.lifespan``).

    Failures are logged but do not block API startup — auth and health routes
    must remain available when TensorFlow or weights are unavailable locally.
    """
    import logging

    log = logging.getLogger(__name__)
    try:
        _scan_service.ensure_model_loaded()
    except Exception:
        log.exception(
            "Scan model preload skipped; inference will retry on first /scans/verify call."
        )

    try:
        _scan_service.ensure_yolo_loaded()
    except Exception:
        log.exception(
            "YOLO preload skipped; live detections will retry on first live poll."
        )


@router.post(
    "/verify",
    response_model=ScanVerifyResponse,
    response_model_by_alias=True,
    summary="Verify an uploaded skin scan image and return prediction metadata",
)
async def verify_scan(
    image: UploadFile = File(...),
    body_part: str | None = Form(
        default=None,
        description="Anatomical zone (e.g. face, trunk, legs_feet) for prior filtering.",
    ),
    current_user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
    x_live_scan_poll: str | None = Header(default=None, alias="X-Live-Scan-Poll"),
) -> ScanVerifyResponse:
    image_bytes = await image.read()
    filename = image.filename or "uploaded-image"
    live_poll = _is_live_scan_poll_header(x_live_scan_poll)
    response = await asyncio.to_thread(
        _scan_service.verify_upload,
        image_bytes,
        filename,
        image.content_type,
        body_part,
        live_poll=live_poll,
    )
    if current_user is not None and not live_poll:
        _persistence_service.persist_verified_scan(
            db,
            user_id=current_user.id,
            image_bytes=image_bytes,
            filename=filename,
            predicted_label=response.predicted_label,
            confidence_percent=response.confidence,
            body_part=response.body_part,
            gradcam_image_base64=response.gradcam_image_base64,
        )
    return response


@router.post(
    "/verify-raw",
    response_model=ScanVerifyResponse,
    response_model_by_alias=True,
    summary="Verify a raw JPEG payload and return prediction metadata",
)
async def verify_scan_raw(
    request: Request,
    current_user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
    x_live_scan_poll: str | None = Header(default=None, alias="X-Live-Scan-Poll"),
    x_upload_filename: str | None = Header(default=None, alias="X-Upload-Filename"),
) -> ScanVerifyResponse:
    image_bytes = await request.body()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image payload.")

    filename = (x_upload_filename or "uploaded-image.jpg").strip() or "uploaded-image.jpg"
    content_type = request.headers.get("content-type")
    live_poll = _is_live_scan_poll_header(x_live_scan_poll)
    response = await asyncio.to_thread(
        _scan_service.verify_upload,
        image_bytes,
        filename,
        content_type,
        None,
        live_poll=live_poll,
    )
    if current_user is not None and not live_poll:
        _persistence_service.persist_verified_scan(
            db,
            user_id=current_user.id,
            image_bytes=image_bytes,
            filename=filename,
            predicted_label=response.predicted_label,
            confidence_percent=response.confidence,
            body_part=response.body_part,
            gradcam_image_base64=response.gradcam_image_base64,
        )
    return response


@router.post(
    "/live-session",
    response_model=LiveSessionSaveResponse,
    summary="Persist the best result of a Unity Live AR Scan session",
)
async def save_live_session(
    payload: LiveSessionSaveRequest,
    current_user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> LiveSessionSaveResponse:
    if current_user is None:
        return LiveSessionSaveResponse(
            saved=False,
            detail="Authentication required to persist live session results.",
            predicted_label=payload.predicted_label,
            confidence_percent=payload.confidence_percent,
            scan_mode=payload.mode,
        )

    record = _persistence_service.persist_live_session_result(
        db,
        user_id=current_user.id,
        predicted_label=payload.predicted_label,
        confidence_percent=payload.confidence_percent,
        scan_mode=payload.mode,
    )
    return LiveSessionSaveResponse(
        saved=True,
        detail="Live session best result saved.",
        scan_id=record.id,
        predicted_label=payload.predicted_label,
        disease_code=record.disease_code,
        confidence_percent=payload.confidence_percent,
        scan_mode=record.scan_mode or payload.mode,
    )


def _is_live_scan_poll_header(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes"}


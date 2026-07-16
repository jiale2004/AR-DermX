"""Scan verification endpoint: upload an image and receive inference output."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import get_scan_verification_service
from app.api.v1.auth import get_optional_current_user
from app.core.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db
from app.schemas.scan import (
    LiveSessionSaveRequest,
    LiveSessionSaveResponse,
    ScanVerifyResponse,
)
from app.services.bounded_upload_reader import BoundedUploadReader
from app.services.scan_persistence_service import ScanPersistenceService

if TYPE_CHECKING:
    from app.services.scan_verification_service import ScanVerificationService

router = APIRouter(prefix="/scans", tags=["scans"])

_persistence_service = ScanPersistenceService()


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
    scan_service: ScanVerificationService = Depends(
        get_scan_verification_service
    ),
    settings: Settings = Depends(get_settings),
) -> ScanVerifyResponse:
    live_poll = _is_live_scan_poll_header(x_live_scan_poll)
    image_bytes = await BoundedUploadReader.read_upload(
        image,
        settings.max_scan_upload_bytes,
    )
    filename = image.filename or "uploaded-image"
    response = await asyncio.to_thread(
        scan_service.verify_upload,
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
    scan_service: ScanVerificationService = Depends(
        get_scan_verification_service
    ),
    settings: Settings = Depends(get_settings),
) -> ScanVerifyResponse:
    live_poll = _is_live_scan_poll_header(x_live_scan_poll)
    image_bytes = await BoundedUploadReader.read_request(
        request,
        settings.max_scan_upload_bytes,
    )
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image payload.")

    filename = (x_upload_filename or "uploaded-image.jpg").strip() or "uploaded-image.jpg"
    content_type = request.headers.get("content-type")
    response = await asyncio.to_thread(
        scan_service.verify_upload,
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

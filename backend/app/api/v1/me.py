"""Authenticated end-user routes (non-sysadmin data)."""

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.v1.auth import get_current_user
from app.db.models import DiseaseInfo, ScanRecord, User
from app.db.session import get_db
from app.schemas.auth import MeResponse
from app.schemas.me import ProfileUpdateRequest, UserScanDetailOut, UserScanOut
from app.services.scan_media_service import ScanMediaKind, ScanMediaService
from app.services.scan_persistence_service import ScanPersistenceService

router = APIRouter(prefix="/me", tags=["me"])
_scan_media_service = ScanMediaService()
_scan_persistence = ScanPersistenceService()

_OPTIONAL_STRING_FIELDS = ("display_name", "sex", "phone", "city")


def _me_response(user: User) -> MeResponse:
    return MeResponse(
        id=user.id,
        email=user.email,
        is_sysadmin=user.is_sysadmin,
        display_name=user.display_name,
        age=user.age,
        sex=user.sex,
        phone=user.phone,
        city=user.city,
    )


def _apply_optional_string(user: User, field: str, value: object) -> None:
    if value is None:
        setattr(user, field, None)
        return
    if not isinstance(value, str):
        setattr(user, field, value)
        return
    trimmed = value.strip()
    setattr(user, field, trimmed if trimmed else None)


def _scan_to_out(scan: ScanRecord, disease_name: str) -> UserScanOut:
    return UserScanOut(
        id=scan.id,
        disease_code=scan.disease_code,
        disease_name=disease_name,
        confidence_score=_scan_persistence.to_api_percent(scan.confidence_score),
        scan_mode=scan.scan_mode,
        has_original_image=_scan_media_service.has_original_image(scan),
        has_gradcam=_scan_media_service.has_gradcam_image(scan),
    )


@router.patch(
    "/profile",
    response_model=MeResponse,
    summary="Update profile details for the signed-in user",
)
def update_my_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeResponse:
    """Persist optional profile fields. Username (`id`) and email are not editable here."""
    fields_set = payload.model_dump(exclude_unset=True)
    for field in _OPTIONAL_STRING_FIELDS:
        if field in fields_set:
            _apply_optional_string(current_user, field, fields_set[field])
    if "age" in fields_set:
        current_user.age = fields_set["age"]
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return _me_response(current_user)


@router.get(
    "/scans",
    response_model=list[UserScanOut],
    summary="List past scan results for the signed-in user",
)
def list_my_scans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[UserScanOut]:
    stmt = (
        select(ScanRecord, DiseaseInfo.disease_name)
        .join(DiseaseInfo, DiseaseInfo.disease_code == ScanRecord.disease_code)
        .options(joinedload(ScanRecord.visualization))
        .where(ScanRecord.user_id == current_user.id)
        .order_by(ScanRecord.id.desc())
    )
    rows = db.execute(stmt).unique().all()
    return [_scan_to_out(scan, name) for scan, name in rows]


@router.get(
    "/scans/{scan_id}",
    response_model=UserScanDetailOut,
    summary="Get one past scan result with media availability flags",
)
def get_my_scan(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserScanDetailOut:
    scan = _scan_media_service.get_owned_scan(
        db,
        user_id=current_user.id,
        scan_id=scan_id,
    )
    disease_name = scan.disease.disease_name if scan.disease is not None else scan.disease_code
    base = _scan_to_out(scan, disease_name)
    return UserScanDetailOut(
        **base.model_dump(),
        body_part=scan.body_part,
    )


@router.get(
    "/scans/{scan_id}/original",
    summary="Download the stored original scan image",
    response_class=FileResponse,
)
def get_my_scan_original_image(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    scan = _scan_media_service.get_owned_scan(
        db,
        user_id=current_user.id,
        scan_id=scan_id,
    )
    path = _scan_media_service.resolve_media_path(scan, ScanMediaKind.ORIGINAL)
    return FileResponse(
        path,
        media_type=_scan_media_service.media_content_type(path),
        filename=f"scan-{scan_id}-original{path.suffix}",
    )


@router.get(
    "/scans/{scan_id}/gradcam",
    summary="Download the stored Grad-CAM overlay for a scan",
    response_class=FileResponse,
)
def get_my_scan_gradcam_image(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    scan = _scan_media_service.get_owned_scan(
        db,
        user_id=current_user.id,
        scan_id=scan_id,
    )
    path = _scan_media_service.resolve_media_path(scan, ScanMediaKind.GRADCAM)
    return FileResponse(
        path,
        media_type=_scan_media_service.media_content_type(path),
        filename=f"scan-{scan_id}-gradcam{path.suffix}",
    )

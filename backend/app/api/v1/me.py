"""Authenticated end-user routes (non-sysadmin data)."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.db.models import DiseaseInfo, ScanRecord, User
from app.db.session import get_db
from app.schemas.auth import MeResponse
from app.schemas.me import ProfileUpdateRequest, UserScanOut

router = APIRouter(prefix="/me", tags=["me"])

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
        .where(ScanRecord.user_id == current_user.id)
        .order_by(ScanRecord.id.desc())
    )
    rows = db.execute(stmt).all()
    return [
        UserScanOut(
            id=scan.id,
            disease_code=scan.disease_code,
            disease_name=name,
            confidence_score=scan.confidence_score,
            scan_mode=scan.scan_mode,
        )
        for scan, name in rows
    ]

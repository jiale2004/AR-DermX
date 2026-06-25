"""Authenticated end-user routes (non-sysadmin data)."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.db.models import DiseaseInfo, ScanRecord, User
from app.db.session import get_db
from app.schemas.me import UserScanOut

router = APIRouter(prefix="/me", tags=["me"])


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

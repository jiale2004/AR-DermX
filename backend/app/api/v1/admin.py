"""Admin routes (sysadmin-only): aggregate stats for the dashboard."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.auth import require_sysadmin
from app.datetime_tz import StoredUtcNormalizer
from app.db.models import DiseaseInfo, ScanRecord, User
from app.db.session import get_db
from app.schemas.admin import (
    AdminUserDetail,
    AdminUserScanRecord,
    DashboardStatsResponse,
    DiseaseScanCount,
    OverviewStats,
)
from app.services.scan_persistence_service import ScanPersistenceService

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_sysadmin)],
)

_scan_persistence = ScanPersistenceService()


@router.get(
    "/stats",
    response_model=DashboardStatsResponse,
    summary="Aggregate counts + scans-per-disease series for the admin dashboard",
)
def get_dashboard_stats(db: Session = Depends(get_db)) -> DashboardStatsResponse:
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    total_sysadmins = (
        db.scalar(
            select(func.count()).select_from(User).where(User.is_sysadmin.is_(True))
        )
        or 0
    )
    total_scans = db.scalar(select(func.count()).select_from(ScanRecord)) or 0
    total_diseases = db.scalar(select(func.count()).select_from(DiseaseInfo)) or 0

    scans_per_disease_stmt = (
        select(
            DiseaseInfo.disease_code,
            DiseaseInfo.disease_name,
            func.count(ScanRecord.id).label("scan_count"),
        )
        .join(
            ScanRecord,
            ScanRecord.disease_code == DiseaseInfo.disease_code,
            isouter=True,
        )
        .group_by(DiseaseInfo.disease_code, DiseaseInfo.disease_name)
        .order_by(func.count(ScanRecord.id).desc())
    )
    series = [
        DiseaseScanCount(
            disease_code=row.disease_code,
            disease_name=row.disease_name,
            scan_count=int(row.scan_count or 0),
        )
        for row in db.execute(scans_per_disease_stmt).all()
    ]

    return DashboardStatsResponse(
        overview=OverviewStats(
            total_users=int(total_users),
            total_sysadmins=int(total_sysadmins),
            total_scans=int(total_scans),
            total_diseases=int(total_diseases),
        ),
        scans_per_disease=series,
    )


@router.get(
    "/users",
    response_model=list[AdminUserDetail],
    summary="List all user details with scan records for sysadmin review",
)
def list_users(db: Session = Depends(get_db)) -> list[AdminUserDetail]:
    users = db.scalars(select(User).order_by(User.id.asc())).all()
    scan_rows = db.execute(
        select(ScanRecord, DiseaseInfo.disease_name)
        .join(DiseaseInfo, DiseaseInfo.disease_code == ScanRecord.disease_code, isouter=True)
        .order_by(ScanRecord.id.desc())
    ).all()

    scans_by_user: dict[str, list[AdminUserScanRecord]] = {}
    for scan, disease_name in scan_rows:
        scans_by_user.setdefault(scan.user_id, []).append(
            AdminUserScanRecord(
                id=scan.id,
                disease_code=scan.disease_code,
                disease_name=disease_name,
                original_image_path=scan.original_image_path,
                confidence_score=_scan_persistence.to_api_percent(scan.confidence_score),
                scan_mode=scan.scan_mode,
            )
        )

    return [
        AdminUserDetail(
            username=user.id,
            email=user.email,
            encrypted_password=user.hashed_password,
            is_sysadmin=user.is_sysadmin,
            register_date=StoredUtcNormalizer.ensure_optional_utc(
                user.register_date
            ),
            last_login_date=StoredUtcNormalizer.ensure_optional_utc(
                user.last_login_date
            ),
            scan_records=scans_by_user.get(user.id, []),
        )
        for user in users
    ]

"""Admin routes (sysadmin-only): aggregate stats for the dashboard."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.auth import require_sysadmin
from app.datetime_tz import StoredUtcNormalizer
from app.db.models import DiseaseInfo, ScanRecord, User
from app.db.session import get_db
from app.schemas.admin import (
    AdminDiseaseOut,
    AdminDiseaseUpdateRequest,
    AdminUserDetail,
    DashboardStatsResponse,
    DiseaseScanCount,
    OverviewStats,
)

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_sysadmin)],
)


def _disease_to_out(disease: DiseaseInfo, scan_count: int) -> AdminDiseaseOut:
    return AdminDiseaseOut(
        disease_code=disease.disease_code,
        disease_name=disease.disease_name,
        description=disease.description,
        clinical_advice=disease.clinical_advice,
        scan_count=scan_count,
    )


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
    summary="List users with account metadata and scan counts (no scan details)",
)
def list_users(db: Session = Depends(get_db)) -> list[AdminUserDetail]:
    users = db.scalars(select(User).order_by(User.id.asc())).all()
    scan_counts = {
        user_id: int(count or 0)
        for user_id, count in db.execute(
            select(ScanRecord.user_id, func.count(ScanRecord.id)).group_by(
                ScanRecord.user_id
            )
        ).all()
    }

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
            scan_count=scan_counts.get(user.id, 0),
        )
        for user in users
    ]


@router.get(
    "/diseases",
    response_model=list[AdminDiseaseOut],
    summary="List disease_info rows with scan counts for sysadmin review",
)
def list_diseases(db: Session = Depends(get_db)) -> list[AdminDiseaseOut]:
    scan_counts = {
        code: int(count or 0)
        for code, count in db.execute(
            select(ScanRecord.disease_code, func.count(ScanRecord.id))
            .group_by(ScanRecord.disease_code)
        ).all()
    }
    diseases = db.scalars(
        select(DiseaseInfo).order_by(DiseaseInfo.disease_name.asc())
    ).all()
    return [
        _disease_to_out(disease, scan_counts.get(disease.disease_code, 0))
        for disease in diseases
    ]


@router.patch(
    "/diseases/{disease_code}",
    response_model=AdminDiseaseOut,
    summary="Update disease name, description, or clinical advice",
)
def update_disease(
    disease_code: str,
    payload: AdminDiseaseUpdateRequest,
    db: Session = Depends(get_db),
) -> AdminDiseaseOut:
    disease = db.get(DiseaseInfo, disease_code)
    if disease is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Disease code '{disease_code}' not found.",
        )
    fields = payload.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide at least one of disease_name, description, clinical_advice.",
        )
    for field, value in fields.items():
        setattr(disease, field, value)
    db.add(disease)
    db.commit()
    db.refresh(disease)
    scan_count = (
        db.scalar(
            select(func.count())
            .select_from(ScanRecord)
            .where(ScanRecord.disease_code == disease.disease_code)
        )
        or 0
    )
    return _disease_to_out(disease, int(scan_count))

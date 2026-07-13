"""Admin API response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class OverviewStats(BaseModel):
    total_users: int
    total_sysadmins: int
    total_scans: int
    total_diseases: int


class DiseaseScanCount(BaseModel):
    disease_code: str
    disease_name: str
    scan_count: int


class DashboardStatsResponse(BaseModel):
    overview: OverviewStats
    scans_per_disease: list[DiseaseScanCount]


class AdminUserScanRecord(BaseModel):
    id: int
    disease_code: str
    disease_name: Optional[str] = None
    original_image_path: str
    confidence_score: float  # Percentage 0–100 (DB stores 0–1; mapped on read)
    scan_mode: str | None = None


class AdminUserDetail(BaseModel):
    username: str
    email: str
    encrypted_password: str
    is_sysadmin: bool
    register_date: Optional[datetime] = None
    last_login_date: Optional[datetime] = None
    scan_records: list[AdminUserScanRecord]

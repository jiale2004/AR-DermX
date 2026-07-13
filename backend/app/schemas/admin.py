"""Admin API response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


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


class AdminUserDetail(BaseModel):
    """Account metadata for sysadmin review.

    Individual scan payloads (disease, confidence, image paths) are omitted for
    privacy — only ``scan_count`` is exposed.
    """

    username: str
    email: str
    encrypted_password: str
    is_sysadmin: bool
    register_date: Optional[datetime] = None
    last_login_date: Optional[datetime] = None
    scan_count: int = Field(
        default=0,
        description="Number of scans for this user (no per-scan details).",
    )


class AdminDiseaseOut(BaseModel):
    """One ``disease_info`` row for admin review (matches Run 004 seed)."""

    disease_code: str
    disease_name: str
    description: str
    clinical_advice: str
    scan_count: int = Field(
        default=0,
        description="Number of scan_records linked to this disease code.",
    )


class AdminDiseaseUpdateRequest(BaseModel):
    """Partial update for disease encyclopedia / triage advice copy."""

    description: Optional[str] = Field(default=None, min_length=1)
    clinical_advice: Optional[str] = Field(default=None, min_length=1)
    disease_name: Optional[str] = Field(default=None, min_length=1, max_length=255)

"""Admin API response schemas."""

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

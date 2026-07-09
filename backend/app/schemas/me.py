"""Schemas for end-user account resources."""

from typing import Optional

from pydantic import BaseModel, Field


class ProfileUpdateRequest(BaseModel):
    """Partial profile update for the signed-in user (FR-13)."""

    display_name: Optional[str] = Field(
        default=None,
        max_length=128,
        description="Optional display name for greetings; login id remains unchanged.",
    )
    age: Optional[int] = Field(
        default=None,
        ge=1,
        le=120,
        description="Optional age in years (1–120). Omit to leave unchanged; send null to clear.",
    )


class UserScanOut(BaseModel):
    """One past scan result for the authenticated user."""

    id: int = Field(description="Scan record id")
    disease_code: str
    disease_name: str
    confidence_score: float
    scan_mode: str | None = Field(
        default=None,
        description="Scan mode: live_ar, static_capture, or null for legacy rows.",
    )

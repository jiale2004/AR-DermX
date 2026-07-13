"""Schemas for end-user account resources."""

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

ProfileSex = Literal["female", "male", "other", "prefer_not_to_say"]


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
    sex: Optional[ProfileSex] = Field(
        default=None,
        description="Optional sex / gender category for triage context.",
    )
    phone: Optional[str] = Field(
        default=None,
        max_length=32,
        description="Optional contact phone number.",
    )
    city: Optional[str] = Field(
        default=None,
        max_length=128,
        description="Optional city or locality.",
    )

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        trimmed = value.strip()
        return trimmed if trimmed else None

    @field_validator("city")
    @classmethod
    def normalize_city(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        trimmed = value.strip()
        return trimmed if trimmed else None


class UserScanOut(BaseModel):
    """One past scan result for the authenticated user."""

    id: int = Field(description="Scan record id")
    disease_code: str
    disease_name: str
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description=(
            "Top-class confidence as a percentage (0–100), matching "
            "`ScanVerifyResponse` `confidence (%)`. DB stores 0–1; API multiplies by 100."
        ),
    )
    scan_mode: str | None = Field(
        default=None,
        description="Scan mode: live_ar, static_capture, or null for legacy rows.",
    )
    has_original_image: bool = Field(
        default=False,
        description="True when the stored original scan image is available.",
    )
    has_gradcam: bool = Field(
        default=False,
        description="True when a persisted Grad-CAM overlay is available.",
    )


class UserScanDetailOut(UserScanOut):
    """Detailed scan metadata for history replay and export."""

    body_part: str | None = Field(
        default=None,
        description="Anatomical zone used during capture, if recorded.",
    )

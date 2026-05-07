"""Schemas for end-user account resources."""

from pydantic import BaseModel, Field


class UserScanOut(BaseModel):
    """One past scan result for the authenticated user."""

    id: int = Field(description="Scan record id")
    disease_code: str
    disease_name: str
    confidence_score: float

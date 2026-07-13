"""SQLAlchemy ORM models — single module for schema clarity and Alembic discovery."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from app.db.base import Base
from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship


class User(Base):
    """Application user; primary key is a stable string identifier (e.g. bootstrap `sysadmin`)."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_sysadmin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sex: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    register_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_login_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    scan_records: Mapped[List["ScanRecord"]] = relationship(
        "ScanRecord",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    password_reset_tokens: Mapped[List["PasswordResetToken"]] = relationship(
        "PasswordResetToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class PasswordResetToken(Base):
    """One-time token for password reset (hash stored; plaintext only for dev tooling)."""

    __tablename__ = "password_reset_tokens"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    user: Mapped["User"] = relationship("User", back_populates="password_reset_tokens")


class DiseaseInfo(Base):
    """Reference data for diagnosable conditions, keyed by `disease_code`."""

    __tablename__ = "disease_info"

    disease_code: Mapped[str] = mapped_column(String(64), primary_key=True)
    disease_name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str] = mapped_column(Text)
    clinical_advice: Mapped[str] = mapped_column(Text)

    scan_records: Mapped[List["ScanRecord"]] = relationship(
        "ScanRecord",
        back_populates="disease",
    )


class ScanRecord(Base):
    """One inference run for a user: stored image path, linked disease, and confidence."""

    __tablename__ = "scan_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"), index=True)
    disease_code: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("disease_info.disease_code"),
        index=True,
    )
    original_image_path: Mapped[str] = mapped_column(String(1024))
    # Stored as probability fraction 0–1; APIs expose percentage 0–100.
    confidence_score: Mapped[float] = mapped_column(Float)
    body_part: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    scan_mode: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="scan_records")
    disease: Mapped["DiseaseInfo"] = relationship(
        "DiseaseInfo",
        back_populates="scan_records",
    )
    visualization: Mapped[Optional["VisualizationRecord"]] = relationship(
        "VisualizationRecord",
        back_populates="scan",
        uselist=False,
        cascade="all, delete-orphan",
    )


class VisualizationRecord(Base):
    """Grad-CAM / overlay artifacts tied 1:1 to a `ScanRecord`."""

    __tablename__ = "visualization_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    scan_id: Mapped[int] = mapped_column(
        ForeignKey("scan_records.id"),
        unique=True,
        index=True,
    )
    heatmap_path: Mapped[str] = mapped_column(String(1024))
    overlay_json_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    scan: Mapped["ScanRecord"] = relationship("ScanRecord", back_populates="visualization")


__all__ = [
    "User",
    "PasswordResetToken",
    "DiseaseInfo",
    "ScanRecord",
    "VisualizationRecord",
]

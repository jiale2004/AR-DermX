from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from app.db.base import Base
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Scan(Base):
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    image_path: Mapped[str] = mapped_column(String(1024))
    status: Mapped[str] = mapped_column(String(64), default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[Optional["User"]] = relationship(  # noqa: F821
        "User", back_populates="scans"
    )
    disease_predictions: Mapped[List["Disease"]] = relationship(  # noqa: F821
        "Disease", back_populates="scan", cascade="all, delete-orphan"
    )
    visualizations: Mapped[List["VizArtifact"]] = relationship(  # noqa: F821
        "VizArtifact", back_populates="scan", cascade="all, delete-orphan"
    )

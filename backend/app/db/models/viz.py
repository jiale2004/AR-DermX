from __future__ import annotations

from typing import Optional

from app.db.base import Base
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class VizArtifact(Base):
    __tablename__ = "viz_artifacts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"), index=True)
    kind: Mapped[str] = mapped_column(String(64))  # e.g. "gradcam", "overlay"
    storage_path: Mapped[str] = mapped_column(String(1024))

    scan: Mapped["Scan"] = relationship("Scan", back_populates="visualizations")  # noqa: F821

from __future__ import annotations

from app.db.base import Base
from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Disease(Base):
    __tablename__ = "disease_predictions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"), index=True)
    label: Mapped[str] = mapped_column(String(128))
    confidence: Mapped[float] = mapped_column(Float)

    scan: Mapped["Scan"] = relationship("Scan", back_populates="disease_predictions")  # noqa: F821

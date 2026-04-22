from __future__ import annotations

from typing import List

from app.db.base import Base
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))

    scans: Mapped[List["Scan"]] = relationship(  # noqa: F821
        "Scan", back_populates="user", cascade="all, delete-orphan"
    )

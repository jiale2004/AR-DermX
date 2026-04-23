"""Database bootstrap: ensure schema exists and seed the system administrator if missing."""

from sqlalchemy import select

from app.core.security import hash_password
from app.db.base import Base
from app.db.models import User
from app.db.session import SessionLocal, engine


def run_startup_db_init() -> None:
    """Create tables when absent and insert the default sysadmin user once."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        admin_id = session.scalar(
            select(User.id).where(User.is_sysadmin.is_(True)).limit(1)
        )
        if admin_id is not None:
            return
        session.add(
            User(
                id="sysadmin",
                email="example@email.com",
                hashed_password=hash_password("123"),
                is_sysadmin=True,
            )
        )
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

"""Database bootstrap: ensure schema exists and seed baseline local data."""

from datetime import datetime, timezone

from sqlalchemy import inspect, text
from sqlalchemy import select

from app.core.security import hash_password
from app.db.base import Base
from app.db.disease_seed import seed_disease_info
from app.db.models import User
from app.db.session import SessionLocal, engine


def run_startup_db_init() -> None:
    """Create tables when absent and insert the default sysadmin user once."""
    Base.metadata.create_all(bind=engine)
    _ensure_user_metadata_columns()
    _ensure_scan_record_columns()
    session = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        admin = session.scalar(
            select(User).where(User.is_sysadmin.is_(True)).limit(1)
        )
        if admin is None:
            session.add(
                User(
                    id="sysadmin",
                    email="example@email.com",
                    hashed_password=hash_password("123"),
                    is_sysadmin=True,
                    register_date=now,
                )
            )
        else:
            if admin.register_date is None:
                admin.register_date = now
        local_user = session.get(User, "jialehew")
        if local_user is not None and local_user.register_date is None:
            local_user.register_date = now
        seed_disease_info(session)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _ensure_user_metadata_columns() -> None:
    """Add metadata columns for existing local databases created before migrations."""
    inspector = inspect(engine)
    user_columns = {column["name"] for column in inspector.get_columns("users")}
    statements = []
    if "register_date" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN register_date DATETIME NULL")
    if "last_login_date" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN last_login_date DATETIME NULL")
    if "display_name" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN display_name VARCHAR(128) NULL")
    if "age" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN age INTEGER NULL")
    if "sex" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN sex VARCHAR(32) NULL")
    if "phone" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN phone VARCHAR(32) NULL")
    if "city" not in user_columns:
        statements.append("ALTER TABLE users ADD COLUMN city VARCHAR(128) NULL")
    if not statements:
        return
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def _ensure_scan_record_columns() -> None:
    """Add optional scan metadata columns to pre-existing scan_records tables."""
    inspector = inspect(engine)
    if "scan_records" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("scan_records")}
    statements: list[str] = []
    if "body_part" not in columns:
        statements.append("ALTER TABLE scan_records ADD COLUMN body_part VARCHAR(32) NULL")
    if "scan_mode" not in columns:
        statements.append("ALTER TABLE scan_records ADD COLUMN scan_mode VARCHAR(32) NULL")
    if not statements:
        return
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

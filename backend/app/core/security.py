"""Security helpers: JWT and password handling."""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import jwt
from app.core.config import get_settings

ALGORITHM = "HS256"


def create_access_token(
    subject: str | int,
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[dict[str, Any]] = None,
) -> str:
    """Issue a signed JWT for API authentication."""
    settings = get_settings()
    to_encode: dict[str, Any] = {"sub": str(subject)}
    if extra_claims:
        to_encode.update(extra_claims)
    expire = datetime.now(timezone.utc) + (
        expires_delta
        if expires_delta
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode["exp"] = expire
    return jwt.encode(
        to_encode, settings.secret_key, algorithm=ALGORITHM
    )


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT; raises jwt exceptions on failure."""
    settings = get_settings()
    return jwt.decode(
        token, settings.secret_key, algorithms=[ALGORITHM]
    )

"""Authentication routes: password login (JWT) and current-user lookup."""

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.db.models import User
from app.db.session import get_db
from app.schemas.auth import LoginRequest, MeResponse, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

_bearer_scheme = HTTPBearer(auto_error=False)

_INVALID_CREDENTIALS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid user ID or password",
)
_UNAUTHENTICATED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authenticated",
    headers={"WWW-Authenticate": "Bearer"},
)


def _decode_or_401(token: str) -> dict:
    try:
        from app.core.security import decode_token

        return decode_token(token)
    except jwt.PyJWTError as exc:
        raise _UNAUTHENTICATED from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """FastAPI dependency: resolve the User for a valid bearer token."""
    if credentials is None or not credentials.credentials:
        raise _UNAUTHENTICATED
    payload = _decode_or_401(credentials.credentials)
    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        raise _UNAUTHENTICATED
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise _UNAUTHENTICATED
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Password login by user_id; returns a JWT for admin access",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.id == payload.user_id))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise _INVALID_CREDENTIALS
    token = create_access_token(
        subject=user.id,
        extra_claims={"is_sysadmin": user.is_sysadmin, "email": user.email},
    )
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        is_sysadmin=user.is_sysadmin,
    )


@router.get(
    "/me",
    response_model=MeResponse,
    summary="Current user from bearer token",
)
def me(current_user: User = Depends(get_current_user)) -> MeResponse:
    return MeResponse(
        id=current_user.id,
        email=current_user.email,
        is_sysadmin=current_user.is_sysadmin,
    )


def require_sysadmin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: allow only users with `is_sysadmin=True`."""
    if not current_user.is_sysadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sysadmin privileges required",
        )
    return current_user

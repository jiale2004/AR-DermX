"""Authentication routes: password login (JWT) and current-user lookup."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import PasswordResetToken, User
from app.db.session import get_db
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    MeResponse,
    MessageResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)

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


def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """Resolve the signed-in user when a valid bearer token is supplied."""
    if credentials is None or not credentials.credentials:
        return None
    try:
        payload = _decode_or_401(credentials.credentials)
    except HTTPException:
        return None
    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        return None
    return db.scalar(select(User).where(User.id == user_id))


def _issue_token(user: User) -> TokenResponse:
    token = create_access_token(
        subject=user.id,
        extra_claims={"is_sysadmin": user.is_sysadmin, "email": user.email},
    )
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        is_sysadmin=user.is_sysadmin,
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an end-user account and return a JWT",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    username_norm = payload.username.strip().lower()
    email_norm = payload.email.strip().lower()
    existing_email = db.scalar(select(User).where(User.email == email_norm))
    if existing_email is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )
    existing_username = db.get(User, username_norm)
    if existing_username is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this username already exists",
        )
    user = User(
        id=username_norm,
        email=email_norm,
        hashed_password=hash_password(payload.password),
        is_sysadmin=False,
        register_date=datetime.now(timezone.utc),
        last_login_date=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _issue_token(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Password login with email (end users) or user_id (e.g. sysadmin); returns a JWT",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    if payload.email is not None:
        email_norm = payload.email.strip().lower()
        user = db.scalar(select(User).where(User.email == email_norm))
    else:
        user = db.scalar(select(User).where(User.id == payload.user_id.strip()))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise _INVALID_CREDENTIALS
    user.last_login_date = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return _issue_token(user)


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    summary="Request a password reset (token emailed in production; optional dev token in response)",
)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db),
) -> ForgotPasswordResponse:
    settings = get_settings()
    email_norm = payload.email.strip().lower()
    user = db.scalar(select(User).where(User.email == email_norm))
    message = (
        "If an account exists for that email, password reset instructions have been sent."
    )
    debug_token: str | None = None
    if user is not None:
        db.execute(
            delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id)
        )
        raw = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw.encode()).hexdigest()
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            )
        )
        db.commit()
        if settings.can_expose_password_reset_token:
            debug_token = raw
    return ForgotPasswordResponse(message=message, debug_reset_token=debug_token)


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Set a new password using a one-time reset token",
)
def reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
) -> MessageResponse:
    token_hash = hashlib.sha256(payload.token.encode()).hexdigest()
    row = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.expires_at > datetime.now(timezone.utc),
        )
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )
    user = db.get(User, row.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )
    user.hashed_password = hash_password(payload.new_password)
    row.used_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message="Password updated. You can sign in with your new password.")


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
        display_name=current_user.display_name,
        age=current_user.age,
        sex=current_user.sex,
        phone=current_user.phone,
        city=current_user.city,
    )


def require_sysadmin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: allow only users with `is_sysadmin=True`."""
    if not current_user.is_sysadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sysadmin privileges required",
        )
    return current_user

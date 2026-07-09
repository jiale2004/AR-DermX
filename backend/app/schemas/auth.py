"""Auth request/response contracts."""

from typing import Optional

from pydantic import BaseModel, EmailStr, Field, model_validator


class RegisterRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=64,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Unique username used as the stable user ID.",
    )
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    password: str = Field(min_length=1)
    email: Optional[EmailStr] = None
    user_id: Optional[str] = Field(None, min_length=1, max_length=64)

    @model_validator(mode="after")
    def exactly_one_login_identifier(self) -> "LoginRequest":
        has_email = self.email is not None
        has_uid = self.user_id is not None and self.user_id.strip() != ""
        if has_email == has_uid:
            raise ValueError("Provide exactly one of email or user_id")
        return self


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    is_sysadmin: bool


class MeResponse(BaseModel):
    id: str
    email: str
    is_sysadmin: bool
    display_name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    debug_reset_token: Optional[str] = None


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10)
    new_password: str = Field(min_length=8, max_length=128)


class MessageResponse(BaseModel):
    message: str

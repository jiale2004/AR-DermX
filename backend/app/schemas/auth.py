"""Auth request/response contracts."""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    is_sysadmin: bool


class MeResponse(BaseModel):
    id: str
    email: str
    is_sysadmin: bool

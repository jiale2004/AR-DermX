"""Application settings (environment-driven)."""

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the API service."""

    model_config = SettingsConfigDict(
        env_file=(".env",),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AR-DermX API"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    environment: str = "development"

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"

    database_url: str = "mysql+pymysql://ardermx:ardermx_secret@localhost:3306/ar_dermx"

    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    models_dir: str = "models"
    h5_weights_file: str = "best_weights_b0.weights.h5"

    #: When True, `POST /auth/forgot-password` includes `debug_reset_token` in the JSON
    #: response so local frontends can complete reset without SMTP. Never enable in production.
    expose_password_reset_token: bool = False

    @property
    def can_expose_password_reset_token(self) -> bool:
        """Allow raw reset tokens only in explicit local/development contexts."""
        return (
            self.expose_password_reset_token
            and self.environment.strip().lower() in {"local", "development", "dev"}
        )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            return [o.strip() for o in v.split(",") if o.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()

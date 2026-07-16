"""Application settings (environment-driven)."""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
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

    secret_key: str = Field(min_length=32)
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"

    database_url: str

    max_scan_upload_bytes: int = Field(
        default=10 * 1024 * 1024,
        ge=1024,
        le=50 * 1024 * 1024,
    )
    scan_rate_limit_window_seconds: int = Field(default=60, ge=1, le=3600)
    scan_static_rate_limit_requests: int = Field(default=10, ge=1, le=10_000)
    scan_live_rate_limit_requests: int = Field(default=60, ge=1, le=10_000)
    scan_live_session_rate_limit_requests: int = Field(default=10, ge=1, le=10_000)

    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    cors_origin_regex: Optional[str] = None

    models_dir: str = "models"
    scans_upload_dir: str = "uploads/scans"
    h5_weights_file: str = "run004.weights.h5"
    #: Warm TensorFlow weights during the FastAPI lifespan (failure is non-fatal).
    preload_scan_model_at_startup: bool = True
    #: Relative to backend/ unless absolute. Empty uses repo runs/detect/train_tight/weights/best.pt
    #: (Grad-CAM pseudo-label model). Override to try external Ultralytics weights (e.g. Roboflow export).
    yolo_weights_path: str = ""
    yolo_detection_enabled: bool = True
    yolo_confidence_threshold: float = 0.25
    preload_yolo_at_startup: bool = True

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

    @property
    def effective_cors_origin_regex(self) -> str | None:
        """Allow LAN-hosted Vite dev servers without opening production CORS."""
        if self.cors_origin_regex:
            return self.cors_origin_regex
        if self.environment.strip().lower() not in {"local", "development", "dev"}:
            return None
        return (
            r"^http://("
            r"localhost|127\.0\.0\.1|"
            r"10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
            r"172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}|"
            r"192\.168\.\d{1,3}\.\d{1,3}"
            r"):(3000|5173)$"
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

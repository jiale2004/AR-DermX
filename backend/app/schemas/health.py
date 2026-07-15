"""Typed health and model-readiness API contracts."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class ModelReadinessResponse(BaseModel):
    """Path-safe snapshot of shared application model readiness."""

    model_config = ConfigDict(frozen=True)

    status: Literal["ready", "degraded"]
    classifier_ready: bool
    classifier_model: str
    yolo_enabled: bool
    yolo_ready: bool
    yolo_model: str

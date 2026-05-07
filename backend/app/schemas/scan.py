"""Schemas for image verification / scan inference responses."""

from pydantic import BaseModel, ConfigDict, Field


class HeatmapSummary(BaseModel):
    shape: list[int] = Field(
        ...,
        description="Heatmap tensor shape [H, W] after Grad-CAM generation.",
    )
    min_value: float = Field(..., description="Minimum activation value.")
    max_value: float = Field(..., description="Maximum activation value.")
    mean_value: float = Field(..., description="Mean activation value.")


class ScanVerifyResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    status: str = Field(..., description="Request status; 'ok' on success.")
    filename: str = Field(..., description="Original uploaded filename.")
    predicted_label: str = Field(..., description="Top predicted disease label/code.")
    confidence: float = Field(..., ge=0.0, le=1.0)
    model_ready: bool = Field(
        ...,
        description="True when the TensorFlow model is loaded and ready.",
    )
    preprocessing: str = Field(
        ...,
        description="Applied preprocessing pipeline for reproducibility.",
    )
    heatmap_summary: HeatmapSummary

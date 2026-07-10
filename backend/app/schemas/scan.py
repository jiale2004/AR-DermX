"""Schemas for image verification / scan inference responses."""

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class HeatmapSummary(BaseModel):
    shape: list[int] = Field(
        ...,
        description="Heatmap tensor shape [H, W] after Grad-CAM generation.",
    )
    min_value: float = Field(..., description="Minimum activation value.")
    max_value: float = Field(..., description="Maximum activation value.")
    mean_value: float = Field(..., description="Mean activation value.")


class PredictionItem(BaseModel):
    """A single class probability after anatomical prior adjustment."""

    label: str = Field(..., description="Classifier label.")
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        serialization_alias="confidence (%)",
        description="Class probability as a percentage (0–100), three decimals.",
    )

    @field_serializer("confidence")
    def serialize_confidence(self, value: float) -> float:
        return round(value, 3)


class DetectionItem(BaseModel):
    """One live-AR region: YOLO box geometry + EfficientNet label on the crop."""

    label: str = Field(
        ...,
        description="Classifier top label for the YOLO-cropped region (raw softmax).",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        serialization_alias="confidence (%)",
        description="Classifier confidence for the cropped region (0–100).",
    )
    x_center: float = Field(..., ge=0.0, le=1.0, description="Normalized box center X.")
    y_center: float = Field(..., ge=0.0, le=1.0, description="Normalized box center Y.")
    width: float = Field(..., ge=0.0, le=1.0, description="Normalized box width.")
    height: float = Field(..., ge=0.0, le=1.0, description="Normalized box height.")

    @field_serializer("confidence")
    def serialize_confidence(self, value: float) -> float:
        return round(value, 3)

    @field_serializer("x_center", "y_center", "width", "height")
    def serialize_box_fields(self, value: float) -> float:
        return round(value, 4)


class ScanVerifyResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    status: str = Field(..., description="Request status; 'ok' on success.")
    filename: str = Field(..., description="Original uploaded filename.")
    predicted_label: str = Field(
        ...,
        description="Top predicted disease label after anatomical prior (when applied).",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        serialization_alias="confidence (%)",
        description=(
            "Top-class probability after anatomical prior adjustment (0–100), three "
            "decimal places. Equals raw confidence when no body part is selected."
        ),
    )
    raw_confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        serialization_alias="raw confidence (%)",
        description=(
            "Top-class raw softmax probability before anatomical prior (0–100), "
            "three decimal places. Matches the class in raw_predicted_label."
        ),
    )
    model_ready: bool = Field(
        ...,
        description="True when the TensorFlow model is loaded and ready.",
    )
    preprocessing: str = Field(
        ...,
        description="Applied preprocessing pipeline for reproducibility.",
    )
    body_part: str = Field(
        default="unspecified",
        description="Anatomical zone used for prior adjustment (echoed from request).",
    )
    anatomical_prior_applied: bool = Field(
        default=False,
        description="True when a body-part prior altered the raw softmax output.",
    )
    raw_predicted_label: str = Field(
        ...,
        description="Top label from the raw model softmax, before any prior.",
    )
    low_confidence: bool = Field(
        default=False,
        description=(
            "True when the top adjusted confidence is below the triage threshold; "
            "clients should advise professional review."
        ),
    )
    disease_code: str | None = Field(
        default=None,
        description="Stable disease_info code for the predicted label, when mapped.",
    )
    triage_level: str = Field(
        default="orange",
        description=(
            "Risk tier for screening triage: red (Immediate), orange (Urgent), "
            "or green (Minor)."
        ),
    )
    clinical_advice: str = Field(
        default="",
        description="Actionable non-diagnostic advice for the predicted condition.",
    )
    top_predictions: list[PredictionItem] = Field(
        default_factory=list,
        description="Top classes after prior adjustment, highest confidence first.",
    )
    detections: list[DetectionItem] = Field(
        default_factory=list,
        description=(
            "Live AR regions: YOLO supplies normalized box coordinates on the 224×224 "
            "frame; label and confidence come from EfficientNet on each crop."
        ),
    )
    heatmap_summary: HeatmapSummary
    gradcam_image_base64: str | None = Field(
        default=None,
        description=(
            "JPEG bytes of the Grad-CAM overlay blended on the resized scan, "
            "standard base64 (no data-URL prefix)."
        ),
    )

    @field_serializer("confidence", "raw_confidence")
    def serialize_confidence_fields(self, value: float) -> float:
        return round(value, 3)


class LiveSessionSaveRequest(BaseModel):
    """Best result from a Unity Live AR Scan session (raw model, no stored image)."""

    predicted_label: str = Field(..., description="Highest-confidence label of the session.")
    confidence_percent: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Confidence of the best session frame (0–100).",
    )
    mode: str = Field(
        default="live_ar",
        description="Scan mode identifier; expected 'live_ar'.",
    )
    session_frame_count: int = Field(
        default=0,
        ge=0,
        description="Number of frames analysed during the live session.",
    )


class LiveSessionSaveResponse(BaseModel):
    """Outcome of persisting a live session's best result."""

    saved: bool = Field(..., description="True when a scan record was written.")
    detail: str = Field(..., description="Human-readable outcome message.")
    scan_id: int | None = Field(default=None, description="Created scan record id, if saved.")
    predicted_label: str = Field(..., description="Echoed best label.")
    disease_code: str | None = Field(default=None, description="Mapped disease code, if resolved.")
    confidence_percent: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Echoed best confidence (0–100).",
    )
    scan_mode: str = Field(default="live_ar", description="Persisted scan mode identifier.")

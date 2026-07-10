"""Map classifier outputs to triage risk levels and clinical advice."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.db.disease_seed import clinical_advice_for_code
from app.ml.classifier_constants import disease_code_for_label

TriageLevel = Literal["red", "orange", "green"]

# Base risk by disease code (FR-06). Low confidence may elevate green → orange.
_BASE_TRIAGE_LEVEL: dict[str, TriageLevel] = {
    "healthy": "green",
    "atopic_dermatitis": "green",
    "acne_and_rosacea": "green",
    "fungal_ringworm": "green",
    "bacterial_cellulitis": "red",
    "herpes_hpv_and_other_stds": "orange",
    "psoriasis_lichen_and_related": "orange",
    "scabies_lyme_and_infestations": "orange",
    "urticaria_hives": "orange",
    "melanoma_skin_cancer_nevi_and_moles": "red",
}

_LOW_CONFIDENCE_ADVICE = (
    "Model confidence is low. Treat this as uncertain screening output and "
    "arrange professional review rather than relying on the predicted class alone."
)


@dataclass(frozen=True)
class TriageResult:
    """Structured triage payload attached to a scan verify response."""

    disease_code: str | None
    triage_level: TriageLevel
    clinical_advice: str


class TriageService:
    """
    Derives High/Medium/Low-style risk tiers from the predicted disease class.

    Levels align with the web ``TriageStatusBadge`` vocabulary:
    ``red`` (Immediate), ``orange`` (Urgent), ``green`` (Minor).
    """

    def evaluate(
        self,
        *,
        predicted_label: str,
        low_confidence: bool,
    ) -> TriageResult:
        disease_code = disease_code_for_label(predicted_label)
        base_level = self._base_level(disease_code)
        triage_level = self._apply_confidence_override(base_level, low_confidence)
        clinical_advice = self._resolve_advice(disease_code, low_confidence)
        return TriageResult(
            disease_code=disease_code,
            triage_level=triage_level,
            clinical_advice=clinical_advice,
        )

    def _base_level(self, disease_code: str | None) -> TriageLevel:
        if disease_code is None:
            return "orange"
        return _BASE_TRIAGE_LEVEL.get(disease_code, "orange")

    def _apply_confidence_override(
        self,
        level: TriageLevel,
        low_confidence: bool,
    ) -> TriageLevel:
        if not low_confidence:
            return level
        if level == "green":
            return "orange"
        return level

    def _resolve_advice(self, disease_code: str | None, low_confidence: bool) -> str:
        if low_confidence:
            return _LOW_CONFIDENCE_ADVICE
        return clinical_advice_for_code(disease_code)

"""
Anatomical prior filtering for the 10-class skin classifier.

The classifier (Run 004) evaluates an image standalone. Body location is a
strong clinical signal the pixels alone do not capture (e.g. ringworm on the
trunk is common; ringworm as the top pick on the face is far less likely than
acne/rosacea or atopic dermatitis). This module applies a Bayesian prior on the
softmax output at the application layer:

    posterior_i  ∝  likelihood_i * prior_i           (then renormalised)

No model weights are modified. Priors are intentionally *soft* — boosts in the
1.1–1.3 range and suppressions in the 0.5–0.8 range — so the image evidence
still dominates. Melanoma (class 10) is never suppressed on any body part, since
missing a malignant lesion is the costliest error in a triage tool.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from app.ml.classifier_constants import NUM_CLASSES, SKIN_CLASS_LABELS


class BodyPart(str, Enum):
    """User-selectable anatomical zones. ``UNSPECIFIED`` applies no prior."""

    FACE = "face"
    SCALP = "scalp"
    TRUNK = "trunk"
    ARMS_HANDS = "arms_hands"
    LEGS_FEET = "legs_feet"
    GROIN = "groin"
    UNSPECIFIED = "unspecified"

    @classmethod
    def from_value(cls, value: str | None) -> "BodyPart":
        """Parse a request string, defaulting to ``UNSPECIFIED`` when unknown."""
        if not value:
            return cls.UNSPECIFIED
        normalised = value.strip().lower().replace("-", "_").replace(" ", "_")
        try:
            return cls(normalised)
        except ValueError:
            return cls.UNSPECIFIED


# Class index reference (must match SKIN_CLASS_LABELS / softmax order):
#   0 Healthy
#   1 Atopic Dermatitis
#   2 Acne and Rosacea
#   3 Fungal Ringworm
#   4 Bacterial Cellulitis
#   5 Herpes, HPV, and Other STDs
#   6 Psoriasis, Lichen Planus, and Related Diseases
#   7 Scabies, Lyme Disease, and Other Infestations and Bites
#   8 Urticaria (Hives)
#   9 Melanoma, Skin Cancer, Nevi, and Moles
#
# Only non-1.0 multipliers are listed; unlisted classes default to 1.0.
# Keep melanoma (index 9) >= 1.0 everywhere.
_ZONE_PRIOR_OVERRIDES: dict[BodyPart, dict[int, float]] = {
    BodyPart.FACE: {
        2: 1.30,  # Acne and Rosacea — strongly facial
        1: 1.20,  # Atopic Dermatitis
        5: 1.15,  # Herpes/HPV (perioral)
        3: 0.60,  # Fungal Ringworm — uncommon as facial top pick
        4: 0.40,  # Bacterial Cellulitis — rare facial presentation here
        7: 0.60,  # Scabies/infestations
    },
    BodyPart.SCALP: {
        6: 1.30,  # Psoriasis/Lichen — scalp psoriasis common
        1: 1.15,  # Atopic Dermatitis
        2: 0.60,  # Acne/Rosacea
        3: 0.80,  # Ringworm (tinea capitis exists, keep mild)
    },
    BodyPart.TRUNK: {
        6: 1.20,  # Psoriasis
        3: 1.20,  # Ringworm (tinea corporis)
        8: 1.20,  # Urticaria
        1: 1.10,  # Atopic Dermatitis
        2: 0.70,  # Acne/Rosacea (less than face)
    },
    BodyPart.ARMS_HANDS: {
        3: 1.20,  # Ringworm
        6: 1.20,  # Psoriasis (extensor surfaces)
        1: 1.15,  # Atopic Dermatitis (flexural)
        8: 1.10,  # Urticaria
        2: 0.60,  # Acne/Rosacea
        5: 0.70,  # STDs
    },
    BodyPart.LEGS_FEET: {
        3: 1.25,  # Ringworm (tinea pedis)
        4: 1.20,  # Cellulitis (lower-leg predilection)
        6: 1.15,  # Psoriasis
        2: 0.50,  # Acne/Rosacea
        5: 0.70,  # STDs
    },
    BodyPart.GROIN: {
        5: 1.30,  # Herpes/HPV/STDs
        3: 1.25,  # Ringworm (tinea cruris)
        7: 1.20,  # Scabies
        2: 0.50,  # Acne/Rosacea
    },
}


def _prior_vector(body_part: BodyPart) -> np.ndarray:
    """Return a length-NUM_CLASSES multiplier vector (defaults of 1.0)."""
    vector = np.ones(NUM_CLASSES, dtype=np.float64)
    for index, multiplier in _ZONE_PRIOR_OVERRIDES.get(body_part, {}).items():
        if 0 <= index < NUM_CLASSES:
            vector[index] = multiplier
    return vector


def apply_anatomical_prior(
    probabilities: np.ndarray,
    body_part: BodyPart,
) -> np.ndarray:
    """
    Return posterior probabilities after applying the body-part prior.

    ``probabilities`` is the raw softmax vector (length NUM_CLASSES). For
    ``UNSPECIFIED`` the input is returned unchanged (normalised). The result is
    always a valid probability distribution summing to 1.
    """
    probs = np.asarray(probabilities, dtype=np.float64).reshape(-1)
    if probs.shape[0] != NUM_CLASSES:
        return probs

    if body_part is BodyPart.UNSPECIFIED:
        total = float(probs.sum())
        return probs / total if total > 0 else probs

    adjusted = probs * _prior_vector(body_part)
    total = float(adjusted.sum())
    if total <= 0:
        # Degenerate case: fall back to the raw distribution.
        raw_total = float(probs.sum())
        return probs / raw_total if raw_total > 0 else probs
    return adjusted / total


def labelled_predictions(probabilities: np.ndarray) -> list[tuple[str, float]]:
    """Pair a probability vector with class labels in classifier order."""
    probs = np.asarray(probabilities, dtype=np.float64).reshape(-1)
    return [(SKIN_CLASS_LABELS[i], float(probs[i])) for i in range(NUM_CLASSES)]

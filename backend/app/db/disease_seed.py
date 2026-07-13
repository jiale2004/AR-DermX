"""Reference rows for classifier-aligned disease metadata."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DiseaseInfo
from app.ml.classifier_constants import SKIN_CLASS_DISEASE_CODES, SKIN_CLASS_LABELS

_DISEASE_OVERVIEWS: dict[str, tuple[str, str]] = {
    "healthy": (
        "No concerning lesion pattern detected by the triage model.",
        "Continue routine skin checks. Seek care if a spot changes or causes concern.",
    ),
    "atopic_dermatitis": (
        "Chronic inflammatory eczema with itchy, dry, or weeping patches.",
        "Moisturise regularly and avoid known triggers. See a clinician if widespread or infected.",
    ),
    "acne_and_rosacea": (
        "Inflammatory or vascular facial skin changes such as papules, pustules, or flushing.",
        "Gentle cleansing and non-comedogenic products help mild cases. Persistent or scarring acne warrants dermatology review.",
    ),
    "fungal_ringworm": (
        "Superficial fungal infection that may appear as a scaly or ring-shaped rash.",
        "Keep the area dry and use antifungal treatment as directed. Seek care if spreading or not improving.",
    ),
    "bacterial_cellulitis": (
        "Bacterial skin infection with redness, warmth, swelling, or pain.",
        "Seek prompt medical evaluation; antibiotics may be required.",
    ),
    "herpes_hpv_and_other_stds": (
        "Viral skin presentations including warts or grouped blisters.",
        "Avoid scratching or sharing towels. A clinician can confirm diagnosis and discuss treatment options.",
    ),
    "psoriasis_lichen_and_related": (
        "Chronic plaques or inflammatory dermatoses such as psoriasis or lichen planus.",
        "Medical management is often needed for control. Discuss topical or systemic options with a clinician.",
    ),
    "scabies_lyme_and_infestations": (
        "Infestations or bite-related eruptions that may be intensely itchy.",
        "Treat household contacts when scabies is suspected. Seek care for spreading rash or systemic symptoms.",
    ),
    "urticaria_hives": (
        "Transient itchy wheals that may relate to allergy, infection, or other triggers.",
        "Antihistamines often help. Seek urgent care if breathing difficulty or facial swelling occurs.",
    ),
    "melanoma_skin_cancer_nevi_and_moles": (
        "Pigmented lesions including moles and melanoma-range patterns.",
        "Any changing, bleeding, or asymmetric lesion should be reviewed by a clinician without delay.",
    ),
}


def clinical_advice_for_code(disease_code: str | None) -> str:
    """Return seeded clinical advice for a disease code, with a safe default."""
    if not disease_code:
        return "Consult a clinician for diagnosis and treatment."
    overview = _DISEASE_OVERVIEWS.get(disease_code)
    if overview is None:
        return "Consult a clinician for diagnosis and treatment."
    return overview[1]


def seed_disease_info(session: Session) -> None:
    """Upsert all 10 Run 004 disease rows; safe to run on every startup.

    Inserts missing codes and refreshes ``disease_name``, ``description``, and
    ``clinical_advice`` when seed copy changes. Legacy codes outside the Run 004
    set are left untouched.
    """
    existing_by_code = {
        row.disease_code: row
        for row in session.scalars(select(DiseaseInfo)).all()
    }
    for code, label in zip(SKIN_CLASS_DISEASE_CODES, SKIN_CLASS_LABELS, strict=True):
        description, advice = _DISEASE_OVERVIEWS.get(
            code,
            ("Triage screening category.", "Consult a clinician for diagnosis and treatment."),
        )
        existing = existing_by_code.get(code)
        if existing is None:
            session.add(
                DiseaseInfo(
                    disease_code=code,
                    disease_name=label,
                    description=description,
                    clinical_advice=advice,
                )
            )
            continue
        existing.disease_name = label
        existing.description = description
        existing.clinical_advice = advice

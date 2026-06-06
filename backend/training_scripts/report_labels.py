"""Compact class labels for evaluation PDF tables and plots."""

from __future__ import annotations

# Keys match ``dataset/final_split`` directory names (same order as training).
_DIRECTORY_TO_REPORT_LABEL: dict[str, str] = {
    "01_Healthy": "01 Healthy",
    "02_Atopic_Dermatitis_Photos": "02 Atopic Dermatitis",
    "03_Acne_And_Rosacea_Photos": "03 Acne & Rosacea",
    "04_Fu_Ringworm": "04 Ringworm",
    "05_Ba_Cellulitis": "05 Cellulitis",
    "06_Herpes_Hpv_And_Other_Stds_Photos": "06 Herpes / HPV / STDs",
    "07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases": "07 Psoriasis / Lichen",
    "08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites": "08 Scabies / Bites",
    "09_Urticaria_Hives": "09 Urticaria",
    "10_Melanoma_Skin_Cancer_Nevi_And_Moles": "10 Melanoma / Nevi",
}


class EvaluationLabelFormatter:
    """Maps long training directory names to short, report-safe display labels."""

    @classmethod
    def report_label(cls, directory_name: str) -> str:
        if directory_name in _DIRECTORY_TO_REPORT_LABEL:
            return _DIRECTORY_TO_REPORT_LABEL[directory_name]
        if len(directory_name) <= 28:
            return directory_name
        return f"{directory_name[:25]}..."

    @classmethod
    def labels_for(cls, directory_names: list[str]) -> list[str]:
        return [cls.report_label(name) for name in directory_names]

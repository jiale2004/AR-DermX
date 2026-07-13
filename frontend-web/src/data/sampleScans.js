/** Demo thumbnails served from `frontend-web/public/samples/` (copied from `assets/sample_scans/`). */
export const HOME_SAMPLE_SCANS = [
  {
    id: "psoriasis",
    filename: "sample_scan_10(P).png",
    title: "Psoriasis / lichen-style",
    description: "Raised plaque pattern from the sample library.",
  },
  {
    id: "acne",
    filename: "sample_scan_03(AC).png",
    title: "Acne / rosacea",
    description: "Facial inflammatory sample from the library.",
  },
  {
    id: "fungal-ringworm",
    filename: "sample_scan_13(FR).png",
    title: "Fungal ringworm",
    description: "Tinea corporis-style annular plaque from the sample library.",
  },
];

export function sampleScanUrl(filename) {
  return `/samples/${encodeURIComponent(filename)}`;
}

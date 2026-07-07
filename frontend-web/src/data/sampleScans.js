/** Demo thumbnails served from `frontend-web/public/samples/` (copied from `assets/sample_scans/`). */
export const HOME_SAMPLE_SCANS = [
  {
    id: "psoriasis",
    filename: "sample_scan_02(P).png",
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
    id: "bacterial",
    filename: "sample_scan_05(BI).png",
    title: "Bacterial infection",
    description: "Cellulitis-style sample from the library.",
  },
  {
    id: "atopic",
    filename: "sample_scan_06(AD).png",
    title: "Atopic dermatitis",
    description: "Eczema/atopic sample from the library.",
  },
];

export function sampleScanUrl(filename) {
  return `/samples/${encodeURIComponent(filename)}`;
}

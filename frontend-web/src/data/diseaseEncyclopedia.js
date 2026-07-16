/**
 * Classifier-aligned disease reference (10 categories).
 * Overviews paraphrase public WHO / NIH sources cited per entry.
 * Keep in sync with mobile-ios DiseaseEncyclopediaData.swift.
 */
export const DISEASE_ENCYCLOPEDIA = [
  {
    id: "healthy",
    name: "Healthy",
    category: "No concerning lesion pattern",
    overview:
      "Routine skin awareness helps people notice new or changing spots early. NIH notes that most melanomas in the skin can be seen without special tools, and melanoma is easier to cure when found before it spreads.",
    commonSigns: [
      "Even skin tone without new persistent rash or spreading redness",
      "Moles that stay stable in size, shape, and colour over time",
      "No painful, weeping, or rapidly enlarging skin lesions",
    ],
    source: {
      organization: "NIH National Cancer Institute",
      title: "Skin Cancer Screening (PDQ)",
      url: "https://www.cancer.gov/types/skin/patient/skin-screening-pdq",
    },
  },
  {
    id: "atopic_dermatitis",
    name: "Atopic Dermatitis",
    category: "Chronic inflammatory eczema",
    overview:
      "Atopic dermatitis (eczema) is a chronic inflammatory skin disease with redness, irritation, and intense itch. NIH reports it is not contagious and often cycles between flares and remissions.",
    commonSigns: [
      "Dry, itchy, inflamed patches that may weep or crust when scratched",
      "Thickened skin in chronically rubbed areas",
      "Common involvement of face, neck, or flexural sites",
    ],
    source: {
      organization: "NIH NIAMS",
      title: "Atopic Dermatitis (Eczema)",
      url: "https://www.niams.nih.gov/health-topics/atopic-dermatitis",
    },
  },
  {
    id: "acne_and_rosacea",
    name: "Acne and Rosacea",
    category: "Inflammatory and vascular facial skin conditions",
    overview:
      "Acne involves comedones and inflammatory papules or pustules. Rosacea is a chronic facial inflammatory condition with flushing, persistent redness, and sometimes papules or pustules without comedones.",
    commonSigns: [
      "Acne: blackheads, whiteheads, inflamed bumps, or cysts on face, chest, or back",
      "Rosacea: central facial redness, visible vessels, or acne-like bumps without comedones",
      "Rosacea may include burning, stinging, or eye irritation",
    ],
    source: {
      organization: "NIH NIAMS",
      title: "Rosacea",
      url: "https://www.niams.nih.gov/health-topics/rosacea",
    },
  },
  {
    id: "fungal_ringworm",
    name: "Fungal Ringworm",
    category: "Superficial dermatophyte infection (tinea corporis)",
    overview:
      "Tinea corporis (ringworm) is a superficial fungal infection that often appears as scaly plaques with an active border and central clearing. WHO guidance supports topical antifungals for limited disease.",
    commonSigns: [
      "Ring-shaped or annular scaly patch with raised border",
      "Itching or peeling at the site",
      "May spread outward on trunk, limbs, or exposed skin",
    ],
    source: {
      organization: "NIH NCBI StatPearls",
      title: "Tinea Corporis",
      url: "https://www.ncbi.nlm.nih.gov/books/NBK544360/",
    },
  },
  {
    id: "bacterial_cellulitis",
    name: "Bacterial Cellulitis",
    category: "Acute bacterial skin infection",
    overview:
      "Cellulitis is an acute bacterial infection of the deep dermis and subcutaneous tissue, commonly caused by streptococci or Staphylococcus aureus. NIH literature describes poorly demarcated warmth, erythema, swelling, and tenderness.",
    commonSigns: [
      "Spreading redness with warmth and swelling",
      "Tenderness over the affected area",
      "Possible fever or systemic illness in more severe cases",
    ],
    source: {
      organization: "NIH NCBI StatPearls",
      title: "Cellulitis",
      url: "https://www.ncbi.nlm.nih.gov/books/NBK549770/",
    },
  },
  {
    id: "herpes_hpv_and_other_stds",
    name: "Herpes, HPV, and Other STDs",
    category: "Viral sexually transmitted skin presentations",
    overview:
      "This class covers viral STI-related skin findings. HSV can cause recurrent blisters or sores; HPV may present as common or anogenital warts. NIH notes HSV is highly prevalent and may recur; WHO provides treatment guidance for HPV-related anogenital warts.",
    commonSigns: [
      "Grouped vesicles, erosions, or recurrent painful sores (herpes)",
      "Raised, rough, or cauliflower-like warts (HPV)",
      "Genital, perianal, or oral mucosal lesions with sexual transmission risk",
    ],
    source: {
      organization: "NIH NIAID",
      title: "Herpes",
      url: "https://www.niaid.nih.gov/diseases-conditions/herpes",
    },
  },
  {
    id: "psoriasis_lichen_and_related",
    name: "Psoriasis, Lichen Planus, and Related Diseases",
    category: "Chronic immune-mediated inflammatory dermatoses",
    overview:
      "Psoriasis is a chronic immune-mediated disease with scaly, inflamed plaques. Lichen planus is an inflammatory disorder with pruritic violaceous papules, often with Wickham striae. NIH describes psoriasis as involving genetics and environmental triggers.",
    commonSigns: [
      "Psoriasis: well-demarcated plaques with silvery scale on elbows, knees, scalp, or trunk",
      "Lichen planus: flat-topped purple papules, often on wrists or ankles",
      "Nail changes or joint symptoms may accompany psoriasis",
    ],
    source: {
      organization: "NIH NIAMS",
      title: "Psoriasis",
      url: "https://www.niams.nih.gov/health-topics/psoriasis",
    },
  },
  {
    id: "scabies_lyme_and_infestations",
    name: "Scabies, Lyme Disease, and Other Infestations and Bites",
    category: "Parasitic, vector-borne, and bite-related eruptions",
    overview:
      "Scabies is a contagious mite infestation with intense itch and rash. Lyme disease, transmitted by some ticks, often begins with erythema migrans, an expanding red rash. WHO classifies scabies as a neglected tropical disease.",
    commonSigns: [
      "Scabies: intense itch, burrows, or rash in web spaces, wrists, or waistline",
      "Lyme: expanding erythema migrans, sometimes with central clearing, at a tick bite site",
      "Linear or grouped papules after insect bites",
    ],
    source: {
      organization: "WHO",
      title: "Scabies fact sheet",
      url: "https://www.who.int/news-room/fact-sheets/detail/scabies",
    },
  },
  {
    id: "urticaria_hives",
    name: "Urticaria (Hives)",
    category: "Mast cell–mediated wheals and angioedema",
    overview:
      "Urticaria (hives) causes transient itchy wheals that may accompany angioedema. NIH-reviewed literature classifies it as acute (< 6 weeks) or chronic (≥ 6 weeks), with second-generation antihistamines as first-line therapy.",
    commonSigns: [
      "Raised, itchy wheals that resolve within 24 hours",
      "Lip, eyelid, or soft-tissue swelling (angioedema)",
      "Triggers may include infection, medicines, or physical stimuli",
    ],
    source: {
      organization: "NIH NCBI StatPearls",
      title: "Chronic Urticaria",
      url: "https://www.ncbi.nlm.nih.gov/books/NBK555910/",
    },
  },
  {
    id: "melanoma_skin_cancer_nevi_and_moles",
    name: "Melanoma, Skin Cancer, Nevi, and Moles",
    category: "Pigmented lesions and skin cancer screening",
    overview:
      "Melanoma arises from pigment-producing cells and may develop in an existing mole or as a new lesion. NIH recommends the ABCDE rule (Asymmetry, Border, Colour, Diameter, Evolving) and notes diagnosis requires tissue evaluation.",
    commonSigns: [
      "Asymmetry, irregular border, or multiple colours in one lesion",
      "Diameter increase or a lesion larger than a pea (~6 mm)",
      "Evolving size, shape, colour, bleeding, or non-healing pigmented spot",
    ],
    source: {
      organization: "NIH National Cancer Institute",
      title: "What Does Melanoma Look Like?",
      url: "https://www.cancer.gov/types/skin/melanoma-photos",
    },
  },
];

/**
 * Case-insensitive substring filter across name, category, overview,
 * and common signs. Empty query returns all entries.
 *
 * @param {string} query
 * @param {typeof DISEASE_ENCYCLOPEDIA} [entries=DISEASE_ENCYCLOPEDIA]
 * @returns {typeof DISEASE_ENCYCLOPEDIA}
 */
export function filterEncyclopediaEntries(query, entries = DISEASE_ENCYCLOPEDIA) {
  const needle = (query ?? "").trim().toLowerCase();
  if (!needle) {
    return entries;
  }
  return entries.filter((disease) => {
    if (disease.name.toLowerCase().includes(needle)) return true;
    if (disease.category.toLowerCase().includes(needle)) return true;
    if (disease.overview.toLowerCase().includes(needle)) return true;
    return disease.commonSigns.some((sign) =>
      sign.toLowerCase().includes(needle),
    );
  });
}

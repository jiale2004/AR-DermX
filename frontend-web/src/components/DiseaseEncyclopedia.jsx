const DISEASE_ENCYCLOPEDIA = [
  {
    name: "Acne",
    category: "Inflammatory follicular condition",
    overview:
      "Acne is a common condition involving blocked pores, oil production, bacteria, and inflammation. It can appear as blackheads, whiteheads, papules, pustules, nodules, or cysts.",
    commonSigns: [
      "Comedones such as blackheads or whiteheads",
      "Inflamed bumps or pus-filled lesions",
      "Possible tenderness, scarring, or post-inflammatory marks",
    ],
    guidance:
      "Escalate persistent, painful, nodular, or scarring acne for clinician review.",
  },
  {
    name: "Atopic Dermatitis",
    category: "Chronic inflammatory eczema subtype",
    overview:
      "Atopic dermatitis is a chronic, relapsing inflammatory skin condition often linked with itch, barrier disruption, and personal or family history of allergies or asthma.",
    commonSigns: [
      "Dry, itchy, inflamed patches",
      "Thickened or scratched skin in chronic areas",
      "Common involvement of face, neck, elbow folds, or knee folds",
    ],
    guidance:
      "Recommend clinical review for widespread flares, infection signs, sleep disruption, or poor response to moisturizers.",
  },
  {
    name: "Bacterial Infections",
    category: "Infectious skin disease group",
    overview:
      "Bacterial skin infections include conditions such as cellulitis, impetigo, and infected wounds. Some can progress quickly and require timely treatment.",
    commonSigns: [
      "Increasing redness, warmth, swelling, or tenderness",
      "Honey-colored crusting, drainage, or pus",
      "Fever, spreading redness, or red streaks in more urgent cases",
    ],
    guidance:
      "Treat rapidly spreading, painful, fever-associated, or eye-adjacent infections as urgent medical situations.",
  },
  {
    name: "Eczema",
    category: "Inflammatory dermatitis group",
    overview:
      "Eczema is a broad term for inflammatory skin reactions that can be triggered by dryness, irritants, allergens, or immune activity.",
    commonSigns: [
      "Itchy, red, dry, or scaly patches",
      "Cracking, weeping, or crusting during flares",
      "Recurring irritation in exposed or flexural areas",
    ],
    guidance:
      "Recommend evaluation when eczema is severe, recurrent, infected, or unclear compared with psoriasis or fungal disease.",
  },
  {
    name: "Fungal Infections",
    category: "Superficial fungal disease group",
    overview:
      "Fungal skin infections include tinea, ringworm, candidiasis, and related conditions. They often grow in warm, moist areas and may spread by contact.",
    commonSigns: [
      "Ring-shaped or scaly patches with active borders",
      "Itching, peeling, or cracking skin",
      "Common involvement of feet, groin, nails, or skin folds",
    ],
    guidance:
      "Escalate extensive, recurrent, scalp, nail, diabetic, or immunocompromised cases for clinician review.",
  },
  {
    name: "Human Papillomavirus",
    category: "Viral skin lesion group",
    overview:
      "Human papillomavirus can cause common warts and other wart-like lesions. Appearance varies by body site and HPV type.",
    commonSigns: [
      "Raised, rough, or cauliflower-like lesions",
      "Small clustered bumps or flat-topped lesions",
      "Possible tenderness when lesions occur on pressure areas",
    ],
    guidance:
      "Recommend clinician review for genital lesions, rapid change, bleeding, diagnostic uncertainty, or immunocompromised users.",
  },
  {
    name: "Melanoma",
    category: "Potentially serious skin cancer",
    overview:
      "Melanoma is a serious skin cancer that may arise from pigment-producing cells. Early recognition and medical evaluation are critical.",
    commonSigns: [
      "Asymmetry, irregular border, multiple colors, or changing diameter",
      "New, changing, bleeding, itching, or non-healing pigmented lesion",
      "A lesion that looks different from the user's other spots",
    ],
    guidance:
      "Any melanoma-like or changing lesion should be treated as high priority for professional dermatology evaluation.",
  },
  {
    name: "Psoriasis",
    category: "Chronic immune-mediated inflammatory disease",
    overview:
      "Psoriasis is a chronic immune-mediated skin condition that can cause sharply defined plaques and may be associated with nail changes or joint symptoms.",
    commonSigns: [
      "Well-demarcated red or darker plaques with silvery scale",
      "Common involvement of elbows, knees, scalp, trunk, or nails",
      "Possible joint pain, stiffness, or swelling",
    ],
    guidance:
      "Recommend medical review for extensive disease, painful cracks, nail involvement, or joint symptoms.",
  },
];

export default function DiseaseEncyclopedia({ className = "mt-6" }) {
  return (
    <section
      aria-labelledby="disease-encyclopedia-heading"
      className={`${className} space-y-4`}
    >
      <div className="card p-4 md:p-6">
        <h3
          id="disease-encyclopedia-heading"
          className="text-lg md:text-xl text-secondary-900"
        >
          Supported condition encyclopedia
        </h3>
        <p className="mt-2 font-body text-sm text-secondary-600">
          Reference notes for the eight classifier categories. This content is
          for triage context and product review only; AR-DermX should not be
          presented as a clinical diagnosis.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        {DISEASE_ENCYCLOPEDIA.map((disease) => (
          <article key={disease.name} className="card p-4 md:p-5">
            <div className="flex flex-col gap-1 border-b border-secondary-100 pb-3">
              <h4 className="text-lg text-secondary-900">{disease.name}</h4>
              <p className="font-body text-xs font-semibold uppercase tracking-wide text-accent-700">
                {disease.category}
              </p>
            </div>

            <p className="mt-3 font-body text-sm leading-6 text-secondary-700">
              {disease.overview}
            </p>

            <div className="mt-4">
              <p className="font-body text-sm font-semibold text-secondary-900">
                Common visual clues
              </p>
              <ul className="mt-2 list-disc space-y-1 pl-5 font-body text-sm text-secondary-700">
                {disease.commonSigns.map((sign) => (
                  <li key={sign}>{sign}</li>
                ))}
              </ul>
            </div>

            <div className="mt-4 rounded-md border border-accent/30 bg-primary-50 px-3 py-2">
              <p className="font-body text-sm text-secondary-800">
                <span className="font-semibold">Triage note:</span>{" "}
                {disease.guidance}
              </p>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

import SwiftUI

/// Static disease information matching the ten categories the classifier supports.
/// Keep encyclopedia data in this file so it stays in the Xcode target without
/// requiring a separate `project.pbxproj` entry. Sync with
/// `frontend-web/src/data/diseaseEncyclopedia.js`.
struct DiseaseInfoView: View {

    private let entries: [DiseaseInfoEntry] = DiseaseInfoEntry.all
    @State private var searchText: String = ""

    private var filteredEntries: [DiseaseInfoEntry] {
        DiseaseInfoEntry.filter(entries, matching: searchText)
    }

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("Disease info")
                        .font(.system(size: 26, weight: .bold))
                        .foregroundColor(BrandColors.primaryInk)

                    Text(
                        "Reference notes for the ten classifier categories. "
                            + "Overviews paraphrase WHO or NIH public guidance. "
                            + "AR-DermX is screening support only."
                    )
                    .font(.callout)
                    .foregroundColor(BrandColors.muted)

                    if filteredEntries.isEmpty {
                        Text("No conditions match “\(searchText)”.")
                            .font(.callout)
                            .foregroundColor(BrandColors.muted)
                            .padding(.vertical, 12)
                    } else {
                        ForEach(filteredEntries) { entry in
                            entryCard(entry)
                        }
                    }
                }
                .padding(20)
            }
            .appScreenBackground()
            .navigationTitle("Info")
            .navigationBarTitleDisplayMode(.inline)
            .searchable(
                text: $searchText,
                placement: .navigationBarDrawer(displayMode: .always),
                prompt: "Search diseases"
            )
        }
        .navigationViewStyle(.stack)
    }

    private func entryCard(_ entry: DiseaseInfoEntry) -> some View {
        ClinicalLayerCard(title: entry.name) {
            Text(entry.category)
                .font(.caption)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.accent)
            Text(entry.overview)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.85))

            Text("Common visual clues")
                .font(.subheadline)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.primaryInk)
            VStack(alignment: .leading, spacing: 4) {
                ForEach(entry.commonSigns, id: \.self) { sign in
                    HStack(alignment: .top, spacing: 6) {
                        Text("•")
                            .foregroundColor(BrandColors.accent)
                        Text(sign)
                            .font(.callout)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.8))
                    }
                }
            }

            Text("Triage note: \(entry.guidance)")
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.85))
                .padding(10)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(BrandColors.insetSurface)
                .clipShape(RoundedRectangle(cornerRadius: 8))

            Link(
                destination: entry.source.url,
                label: {
                    Text("Source: \(entry.source.organization) — \(entry.source.title)")
                        .font(.caption)
                        .foregroundColor(BrandColors.accent)
                }
            )
        }
    }
}

// MARK: - Encyclopedia data

private struct DiseaseInfoSource: Equatable {
    let organization: String
    let title: String
    let url: URL
}

private struct DiseaseInfoEntry: Identifiable, Equatable {
    let id: String
    let name: String
    let category: String
    let overview: String
    let commonSigns: [String]
    let guidance: String
    let source: DiseaseInfoSource

    func matches(_ query: String) -> Bool {
        let needle = query.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        if needle.isEmpty {
            return true
        }
        if name.lowercased().contains(needle) { return true }
        if category.lowercased().contains(needle) { return true }
        if overview.lowercased().contains(needle) { return true }
        if guidance.lowercased().contains(needle) { return true }
        return commonSigns.contains { $0.lowercased().contains(needle) }
    }

    static func filter(_ entries: [DiseaseInfoEntry], matching query: String) -> [DiseaseInfoEntry] {
        let needle = query.trimmingCharacters(in: .whitespacesAndNewlines)
        if needle.isEmpty {
            return entries
        }
        return entries.filter { $0.matches(needle) }
    }

    static let all: [DiseaseInfoEntry] = [
        DiseaseInfoEntry(
            id: "healthy",
            name: "Healthy",
            category: "No concerning lesion pattern",
            overview: "Routine skin awareness helps people notice new or changing spots early. NIH notes that most melanomas in the skin can be seen without special tools, and melanoma is easier to cure when found before it spreads.",
            commonSigns: [
                "Even skin tone without new persistent rash or spreading redness",
                "Moles that stay stable in size, shape, and colour over time",
                "No painful, weeping, or rapidly enlarging skin lesions"
            ],
            guidance: "Continue periodic self-checks and sun protection. Seek clinician review if any spot changes, bleeds, itches persistently, or looks different from your other lesions.",
            source: DiseaseInfoSource(
                organization: "NIH National Cancer Institute",
                title: "Skin Cancer Screening (PDQ)",
                url: URL(string: "https://www.cancer.gov/types/skin/patient/skin-screening-pdq")!
            )
        ),
        DiseaseInfoEntry(
            id: "atopic_dermatitis",
            name: "Atopic Dermatitis",
            category: "Chronic inflammatory eczema",
            overview: "Atopic dermatitis (eczema) is a chronic inflammatory skin disease with redness, irritation, and intense itch. NIH reports it is not contagious and often cycles between flares and remissions.",
            commonSigns: [
                "Dry, itchy, inflamed patches that may weep or crust when scratched",
                "Thickened skin in chronically rubbed areas",
                "Common involvement of face, neck, or flexural sites"
            ],
            guidance: "Moisturise regularly and avoid known triggers. Seek care for widespread flares, signs of infection, or sleep disruption.",
            source: DiseaseInfoSource(
                organization: "NIH NIAMS",
                title: "Atopic Dermatitis (Eczema)",
                url: URL(string: "https://www.niams.nih.gov/health-topics/atopic-dermatitis")!
            )
        ),
        DiseaseInfoEntry(
            id: "acne_and_rosacea",
            name: "Acne and Rosacea",
            category: "Inflammatory and vascular facial skin conditions",
            overview: "Acne involves comedones and inflammatory papules or pustules. Rosacea is a chronic facial inflammatory condition with flushing, persistent redness, and sometimes papules or pustules without comedones.",
            commonSigns: [
                "Acne: blackheads, whiteheads, inflamed bumps, or cysts on face, chest, or back",
                "Rosacea: central facial redness, visible vessels, or acne-like bumps without comedones",
                "Rosacea may include burning, stinging, or eye irritation"
            ],
            guidance: "Escalate painful nodular acne, scarring acne, or persistent rosacea affecting eyes or quality of life for dermatology review.",
            source: DiseaseInfoSource(
                organization: "NIH NIAMS",
                title: "Rosacea",
                url: URL(string: "https://www.niams.nih.gov/health-topics/rosacea")!
            )
        ),
        DiseaseInfoEntry(
            id: "fungal_ringworm",
            name: "Fungal Ringworm",
            category: "Superficial dermatophyte infection (tinea corporis)",
            overview: "Tinea corporis (ringworm) is a superficial fungal infection that often appears as scaly plaques with an active border and central clearing. WHO guidance supports topical antifungals for limited disease.",
            commonSigns: [
                "Ring-shaped or annular scaly patch with raised border",
                "Itching or peeling at the site",
                "May spread outward on trunk, limbs, or exposed skin"
            ],
            guidance: "Keep the area dry and use directed antifungal treatment. Seek care if lesions are extensive, scalp or nail involvement is suspected, or treatment fails.",
            source: DiseaseInfoSource(
                organization: "NIH NCBI StatPearls",
                title: "Tinea Corporis",
                url: URL(string: "https://www.ncbi.nlm.nih.gov/books/NBK544360/")!
            )
        ),
        DiseaseInfoEntry(
            id: "bacterial_cellulitis",
            name: "Bacterial Cellulitis",
            category: "Acute bacterial skin infection",
            overview: "Cellulitis is an acute bacterial infection of the deep dermis and subcutaneous tissue, commonly caused by streptococci or Staphylococcus aureus. NIH literature describes poorly demarcated warmth, erythema, swelling, and tenderness.",
            commonSigns: [
                "Spreading redness with warmth and swelling",
                "Tenderness over the affected area",
                "Possible fever or systemic illness in more severe cases"
            ],
            guidance: "Treat rapidly spreading, painful, or fever-associated infection as urgent. Prompt antibiotics are often required.",
            source: DiseaseInfoSource(
                organization: "NIH NCBI StatPearls",
                title: "Cellulitis",
                url: URL(string: "https://www.ncbi.nlm.nih.gov/books/NBK549770/")!
            )
        ),
        DiseaseInfoEntry(
            id: "herpes_hpv_and_other_stds",
            name: "Herpes, HPV, and Other STDs",
            category: "Viral sexually transmitted skin presentations",
            overview: "This class covers viral STI-related skin findings. HSV can cause recurrent blisters or sores; HPV may present as common or anogenital warts. NIH notes HSV is highly prevalent and may recur; WHO provides treatment guidance for HPV-related anogenital warts.",
            commonSigns: [
                "Grouped vesicles, erosions, or recurrent painful sores (herpes)",
                "Raised, rough, or cauliflower-like warts (HPV)",
                "Genital, perianal, or oral mucosal lesions with sexual transmission risk"
            ],
            guidance: "Seek clinician confirmation and partner counselling. Genital lesions, immunocompromise, or eye involvement warrant prompt medical review.",
            source: DiseaseInfoSource(
                organization: "NIH NIAID",
                title: "Herpes",
                url: URL(string: "https://www.niaid.nih.gov/diseases-conditions/herpes")!
            )
        ),
        DiseaseInfoEntry(
            id: "psoriasis_lichen_and_related",
            name: "Psoriasis, Lichen Planus, and Related Diseases",
            category: "Chronic immune-mediated inflammatory dermatoses",
            overview: "Psoriasis is a chronic immune-mediated disease with scaly, inflamed plaques. Lichen planus is an inflammatory disorder with pruritic violaceous papules, often with Wickham striae. NIH describes psoriasis as involving genetics and environmental triggers.",
            commonSigns: [
                "Psoriasis: well-demarcated plaques with silvery scale on elbows, knees, scalp, or trunk",
                "Lichen planus: flat-topped purple papules, often on wrists or ankles",
                "Nail changes or joint symptoms may accompany psoriasis"
            ],
            guidance: "Medical management is often needed. Refer extensive, painful, nail-involved, or joint-symptom cases for specialist care.",
            source: DiseaseInfoSource(
                organization: "NIH NIAMS",
                title: "Psoriasis",
                url: URL(string: "https://www.niams.nih.gov/health-topics/psoriasis")!
            )
        ),
        DiseaseInfoEntry(
            id: "scabies_lyme_and_infestations",
            name: "Scabies, Lyme Disease, and Other Infestations and Bites",
            category: "Parasitic, vector-borne, and bite-related eruptions",
            overview: "Scabies is a contagious mite infestation with intense itch and rash. Lyme disease, transmitted by some ticks, often begins with erythema migrans, an expanding red rash. WHO classifies scabies as a neglected tropical disease.",
            commonSigns: [
                "Scabies: intense itch, burrows, or rash in web spaces, wrists, or waistline",
                "Lyme: expanding erythema migrans, sometimes with central clearing, at a tick bite site",
                "Linear or grouped papules after insect bites"
            ],
            guidance: "Treat suspected scabies promptly and consider household contacts. Treat erythema migrans or spreading post-tick rash without delay.",
            source: DiseaseInfoSource(
                organization: "WHO",
                title: "Scabies fact sheet",
                url: URL(string: "https://www.who.int/news-room/fact-sheets/detail/scabies")!
            )
        ),
        DiseaseInfoEntry(
            id: "urticaria_hives",
            name: "Urticaria (Hives)",
            category: "Mast cell–mediated wheals and angioedema",
            overview: "Urticaria (hives) causes transient itchy wheals that may accompany angioedema. NIH-reviewed literature classifies it as acute (< 6 weeks) or chronic (≥ 6 weeks), with second-generation antihistamines as first-line therapy.",
            commonSigns: [
                "Raised, itchy wheals that resolve within 24 hours",
                "Lip, eyelid, or soft-tissue swelling (angioedema)",
                "Triggers may include infection, medicines, or physical stimuli"
            ],
            guidance: "Seek emergency care for breathing difficulty, throat tightness, or facial swelling. Persistent or recurrent hives warrant clinician review.",
            source: DiseaseInfoSource(
                organization: "NIH NCBI StatPearls",
                title: "Chronic Urticaria",
                url: URL(string: "https://www.ncbi.nlm.nih.gov/books/NBK555910/")!
            )
        ),
        DiseaseInfoEntry(
            id: "melanoma_skin_cancer_nevi_and_moles",
            name: "Melanoma, Skin Cancer, Nevi, and Moles",
            category: "Pigmented lesions and skin cancer screening",
            overview: "Melanoma arises from pigment-producing cells and may develop in an existing mole or as a new lesion. NIH recommends the ABCDE rule (Asymmetry, Border, Colour, Diameter, Evolving) and notes diagnosis requires tissue evaluation.",
            commonSigns: [
                "Asymmetry, irregular border, or multiple colours in one lesion",
                "Diameter increase or a lesion larger than a pea (~6 mm)",
                "Evolving size, shape, colour, bleeding, or non-healing pigmented spot"
            ],
            guidance: "Treat any changing, bleeding, or suspicious pigmented lesion as high priority for professional dermatology evaluation.",
            source: DiseaseInfoSource(
                organization: "NIH National Cancer Institute",
                title: "What Does Melanoma Look Like?",
                url: URL(string: "https://www.cancer.gov/types/skin/melanoma-photos")!
            )
        )
    ]
}

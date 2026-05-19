import SwiftUI

/// Static disease information matching the eight categories the model
/// supports. Source of truth currently lives in `frontend-web`'s encyclopedia
/// component; this view is intentionally kept in sync by copy until a
/// backend `disease_info` endpoint is finalised.
struct DiseaseInfoView: View {

    private let entries: [DiseaseInfoEntry] = DiseaseInfoEntry.all

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("Disease info")
                            .font(.system(size: 26, weight: .bold))
                            .foregroundColor(BrandColors.primaryInk)

                        ForEach(entries) { entry in
                            entryCard(entry)
                        }
                    }
                    .padding(20)
                }
            }
            .navigationTitle("Info")
            .navigationBarHidden(true)
        }
        .navigationViewStyle(.stack)
    }

    private func entryCard(_ entry: DiseaseInfoEntry) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(entry.name).font(.headline).foregroundColor(BrandColors.primaryInk)
            Text(entry.category)
                .font(.caption)
                .foregroundColor(BrandColors.accent)
            Text(entry.overview)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.8))
                .padding(.top, 4)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}

struct DiseaseInfoEntry: Identifiable {
    let id: String
    let name: String
    let category: String
    let overview: String

    static let all: [DiseaseInfoEntry] = [
        DiseaseInfoEntry(
            id: "acne",
            name: "Acne",
            category: "Common inflammatory skin condition",
            overview: "Clogged pores producing whiteheads, blackheads, papules, or pustules. Often on the face, chest, or back. Consult a dermatologist if scarring or cystic acne appears."
        ),
        DiseaseInfoEntry(
            id: "eczema",
            name: "Eczema",
            category: "Itchy, inflamed skin",
            overview: "Dry, scaly, or weeping patches with intense itch. Triggers include irritants, allergens, and stress. Moisturisers and topical steroids help mild cases."
        ),
        DiseaseInfoEntry(
            id: "atopic-dermatitis",
            name: "Atopic Dermatitis",
            category: "Chronic eczema subtype",
            overview: "Recurring inflamed and itchy patches, often beginning in childhood. May co-occur with asthma or allergic rhinitis."
        ),
        DiseaseInfoEntry(
            id: "bacterial",
            name: "Bacterial Infection",
            category: "Skin infection",
            overview: "Redness, warmth, swelling, possible pus. Seek prompt medical evaluation; antibiotics may be required."
        ),
        DiseaseInfoEntry(
            id: "fungal",
            name: "Fungal Infection",
            category: "Skin infection",
            overview: "Itchy, scaly, or ring-shaped rash, often spreading outward. Antifungal creams treat most common cases."
        ),
        DiseaseInfoEntry(
            id: "hpv",
            name: "Human Papillomavirus (HPV)",
            category: "Viral skin condition",
            overview: "Often presents as warts on hands, feet, or genital area. Treatment options include topical therapies, cryotherapy, or clinical removal."
        ),
        DiseaseInfoEntry(
            id: "psoriasis",
            name: "Psoriasis",
            category: "Autoimmune skin condition",
            overview: "Thick, silvery scaly plaques typically on elbows, knees, or scalp. Long-term management is medical; topicals, biologics, and lifestyle measures all play a role."
        ),
        DiseaseInfoEntry(
            id: "melanoma",
            name: "Melanoma",
            category: "Serious skin cancer",
            overview: "A pigmented lesion that changes in size, shape, colour, or texture. Any suspicious mole should be reviewed by a clinician without delay."
        )
    ]
}

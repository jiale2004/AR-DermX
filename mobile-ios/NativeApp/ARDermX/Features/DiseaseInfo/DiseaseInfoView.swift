import SwiftUI

/// Static disease information matching the ten categories the classifier supports.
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

                        Text(
                            "Reference notes for the ten classifier categories. "
                                + "Overviews paraphrase WHO or NIH public guidance. "
                                + "AR-DermX is screening support only."
                        )
                        .font(.callout)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.75))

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
        VStack(alignment: .leading, spacing: 10) {
            Text(entry.name)
                .font(.headline)
                .foregroundColor(BrandColors.primaryInk)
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
                .background(BrandColors.primary.opacity(0.55))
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
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}

import SwiftUI

/// Risk tier returned by the backend triage service (FR-06).
enum TriageLevel: String {
    case red
    case orange
    case green

    static func from(_ rawValue: String?) -> TriageLevel {
        switch rawValue?.lowercased() {
        case "red":
            return .red
        case "green":
            return .green
        default:
            return .orange
        }
    }

    var displayLabel: String {
        switch self {
        case .red: return "Immediate"
        case .orange: return "Urgent"
        case .green: return "Minor"
        }
    }

    var tint: Color {
        switch self {
        case .red: return Color(red: 0.83, green: 0.18, blue: 0.18)
        case .orange: return Color(red: 0.96, green: 0.49, blue: 0.0)
        case .green: return Color(red: 0.22, green: 0.56, blue: 0.24)
        }
    }
}

/// Compact badge mirroring the web `TriageStatusBadge` component.
struct TriageStatusBadge: View {

    let level: TriageLevel

    var body: some View {
        HStack(spacing: 6) {
            Circle()
                .fill(level.tint)
                .frame(width: 8, height: 8)
            Text(level.displayLabel.uppercased())
                .font(.caption.weight(.semibold))
                .tracking(0.6)
                .foregroundColor(level.tint)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 5)
        .background(level.tint.opacity(0.12))
        .overlay(
            RoundedRectangle(cornerRadius: 999)
                .stroke(level.tint.opacity(0.3), lineWidth: 1)
        )
        .clipShape(Capsule())
    }
}

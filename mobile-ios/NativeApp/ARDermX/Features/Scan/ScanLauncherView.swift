import SwiftUI

/// Entry point for the AR scan flow. While Unity is not embedded, this view
/// shows the planned capture guidance and surfaces a friendly error when the
/// user taps "Start AR capture".
struct ScanLauncherView: View {

    @EnvironmentObject private var environment: AppEnvironment
    @State private var coordinator: ScanCoordinator?

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("AR skin scan")
                            .font(.system(size: 26, weight: .bold))
                            .foregroundColor(BrandColors.primaryInk)
                        Text("AR-DermX will guide your camera distance and lighting before capturing the image.")
                            .font(.callout)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.75))

                        guidanceCard

                        if let coordinator = coordinator {
                            ScanLauncherContent(coordinator: coordinator)
                        } else {
                            ProgressView()
                        }
                    }
                    .padding(20)
                }
            }
            .navigationTitle("Scan")
            .onAppear { ensureCoordinator() }
        }
        .navigationViewStyle(.stack)
    }

    private var guidanceCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("Distance: 12–20 cm", systemImage: "ruler")
            Label("Lighting: even, no harsh shadows", systemImage: "sun.max")
            Label("Hold still while the AR guide locks", systemImage: "hand.raised")
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .foregroundColor(BrandColors.primaryInk)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private func ensureCoordinator() {
        guard coordinator == nil else { return }
        coordinator = ScanCoordinator(
            unityBridge: environment.unityBridge,
            apiClient: environment.apiClient,
            hostConfigProvider: {
                UnityScanHostConfig(
                    apiBaseURL: environment.configuration.baseURL,
                    accessToken: environment.keychain.readToken()
                )
            }
        )
    }
}

private struct ScanLauncherContent: View {

    @EnvironmentObject private var environment: AppEnvironment
    @ObservedObject var coordinator: ScanCoordinator

    var body: some View {
        switch coordinator.state {
        case .idle:
            if environment.unityBridge.isAvailable {
                startButton
            } else {
                unityUnavailableCard
            }
        case .launchingUnity, .capturing:
            ProgressView("Opening AR camera…")
        case .selectingBodyPart(let capture):
            BodyPartSelectionView(preview: capture.preview) { bodyPart in
                coordinator.submitBodyPart(bodyPart)
            }
        case .uploading:
            ProgressView("Uploading…")
        case .result(let response, let preview):
            VStack(alignment: .leading, spacing: 12) {
                ScanResultView(response: response, preview: preview)
                Button("Scan again") { coordinator.retryScan() }
                    .foregroundColor(BrandColors.accent)
            }
        case .failure(let message):
            VStack(alignment: .leading, spacing: 8) {
                Text(message).foregroundColor(.red).font(.callout)
                Button("Try again") { coordinator.retryScan() }
                    .foregroundColor(BrandColors.accent)
            }
        }
    }

    private var unityUnavailableCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label("AR capture unavailable", systemImage: "exclamationmark.triangle")
                .font(.headline)
                .foregroundColor(BrandColors.primaryInk)

            Text("This build does not include the embedded Unity AR module. On your Mac:")
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.8))

            VStack(alignment: .leading, spacing: 6) {
                Text("1. Run mobile-ios/NativeApp/scripts/prepare-unity-integration.sh")
                Text("2. Open ARDermX.xcworkspace — Project Navigator must show ARDermX and Unity-iPhone")
                Text("3. Run scheme ARDermX-Unity (builds UnityFramework automatically)")
                Text("4. In Unity-iPhone, set Data folder target membership to UnityFramework only")
            }
            .font(.caption)
            .foregroundColor(BrandColors.primaryInk.opacity(0.75))

            Text("Settings → Backend shows “Unity AR available: Yes” when the build is correct.")
                .font(.caption)
                .foregroundColor(BrandColors.accent)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private var startButton: some View {
        Button {
            coordinator.startScan()
        } label: {
                HStack(spacing: 8) {
                    Spacer()
                    Image(systemName: "camera.viewfinder")
                    Text("Start AR scan")
                        .font(.system(size: 17, weight: .bold))
                    Spacer()
                }
            .padding(.vertical, 14)
            .background(BrandColors.accent)
            .foregroundColor(BrandColors.accentInk)
            .clipShape(RoundedRectangle(cornerRadius: 10))
        }
    }
}

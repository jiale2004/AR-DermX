import SwiftUI

/// Entry point for the AR scan flow. While Unity is not embedded, this view
/// shows the planned capture guidance and surfaces a friendly error when the
/// user taps "Start AR capture".
struct ScanLauncherView: View {

    @EnvironmentObject private var environment: AppEnvironment
    @State private var coordinator: ScanCoordinator?

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("AR skin scan")
                        .font(.system(size: 26, weight: .bold))
                        .foregroundColor(BrandColors.primaryInk)
                    Text("AR-DermX will guide your camera distance and lighting before capturing the image.")
                        .font(.callout)
                        .foregroundColor(BrandColors.muted)

                    ClinicalLayerCard(title: "Before you scan") {
                        VStack(alignment: .leading, spacing: 8) {
                            Label("Distance: 12–20 cm", systemImage: "ruler")
                            Label("Lighting: even, no harsh shadows", systemImage: "sun.max")
                            Label("Hold still while the AR guide locks", systemImage: "hand.raised")
                        }
                        .font(.callout)
                        .foregroundColor(BrandColors.primaryInk)
                    }

                    if let coordinator = coordinator {
                        ScanLauncherContent(coordinator: coordinator)
                    } else {
                        ProgressView()
                    }
                }
                .padding(20)
            }
            .appScreenBackground()
            .navigationTitle("Scan")
            .onAppear { ensureCoordinator() }
        }
        .navigationViewStyle(.stack)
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
    @State private var showConsentSheet = false
    @State private var pendingAction: PendingScanAction?

    private enum PendingScanAction {
        case arScan
        case galleryUpload
    }

    var body: some View {
        switch coordinator.state {
        case .idle:
            if environment.unityBridge.isAvailable {
                VStack(spacing: 12) {
                    startButton
                    uploadButton
                }
                .sheet(isPresented: $showConsentSheet) {
                    consentSheet
                }
            } else {
                VStack(spacing: 12) {
                    unityUnavailableCard
                    uploadButton
                }
                .sheet(isPresented: $showConsentSheet) {
                    consentSheet
                }
            }
        case .launchingUnity, .capturing:
            ProgressView("Opening AR camera…")
        case .selectingBodyPart(let captures):
            BodyPartSelectionView(
                preview: captures.first?.preview,
                imageCount: captures.count
            ) { bodyPart in
                coordinator.submitBodyPart(bodyPart)
            }
        case .uploading(let current, let total):
            BatchUploadProgressView(current: current, total: total)
        case .result(let response, let preview):
            VStack(alignment: .leading, spacing: 12) {
                ScanResultView(response: response, preview: preview)
                Button("Scan again") { coordinator.retryScan() }
                    .foregroundColor(BrandColors.accent)
            }
        case .batchResult(let items):
            VStack(alignment: .leading, spacing: 12) {
                BatchScanResultsView(items: items)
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
        ClinicalLayerCard(title: "AR capture unavailable", headerTint: Color.orange.opacity(0.25)) {
            Text("This build does not include the embedded Unity AR module. On your Mac:")
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.85))

            VStack(alignment: .leading, spacing: 6) {
                Text("1. Run mobile-ios/NativeApp/scripts/prepare-unity-integration.sh")
                Text("2. Open ARDermX.xcworkspace — Project Navigator must show ARDermX and Unity-iPhone")
                Text("3. Run scheme ARDermX-Unity (builds UnityFramework automatically)")
                Text("4. In Unity-iPhone, set Data folder target membership to UnityFramework only")
            }
            .font(.caption)
            .foregroundColor(BrandColors.muted)
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(BrandColors.insetSurface)
            .clipShape(RoundedRectangle(cornerRadius: 8))

            Text("Settings → Backend shows “Unity AR available: Yes” when the build is correct.")
                .font(.caption)
                .foregroundColor(BrandColors.accent)
        }
    }

    private var startButton: some View {
        Button {
            requestScan(action: .arScan)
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

    private var consentSheet: some View {
        ConsentView(
            onAccepted: {
                showConsentSheet = false
                performPendingAction()
            },
            onCancelled: {
                showConsentSheet = false
                pendingAction = nil
            }
        )
    }

    private var uploadButton: some View {
        VStack(spacing: 8) {
            Button {
                requestScan(action: .galleryUpload)
            } label: {
                HStack(spacing: 8) {
                    Spacer()
                    Image(systemName: "photo.on.rectangle.angled")
                    Text("Upload from gallery")
                        .font(.system(size: 17, weight: .semibold))
                    Spacer()
                }
                .padding(.vertical, 14)
                .background(BrandColors.primarySurface)
                .foregroundColor(BrandColors.primaryInk)
                .overlay(
                    RoundedRectangle(cornerRadius: 10)
                        .stroke(BrandColors.accent.opacity(0.45), lineWidth: 1.5)
                )
                .clipShape(RoundedRectangle(cornerRadius: 10))
            }
            .accessibilityLabel("Upload up to 100 images from gallery")

            Text("You can select multiple images. Larger batches may take several minutes to upload and process.")
                .font(.caption)
                .foregroundColor(BrandColors.muted)
                .frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    private func requestScan(action: PendingScanAction) {
        if ConsentStore.shared.hasAcceptedConsent {
            pendingAction = action
            performPendingAction()
            return
        }
        pendingAction = action
        showConsentSheet = true
    }

    private func performPendingAction() {
        guard let pendingAction else { return }
        switch pendingAction {
        case .arScan:
            coordinator.startScan()
        case .galleryUpload:
            coordinator.startGalleryUpload()
        }
        self.pendingAction = nil
    }
}

import PhotosUI
import UIKit

/// A JPEG image selected from the system photo library.
struct GalleryPickedImage {
    let data: Data
    let suggestedFilename: String
}

/// Presents the system photo picker when Unity or the Scan tab requests a gallery upload.
///
/// When `selectionLimit` is greater than one, iOS shows the built-in multi-select UI
/// with an **Add** confirmation button in the navigation bar.
@MainActor
final class GalleryImagePickerCoordinator: NSObject, PHPickerViewControllerDelegate {

    static let maximumSelectionCount = 100

    static let shared = GalleryImagePickerCoordinator()

    private var completion: ((Result<[GalleryPickedImage], Error>) -> Void)?

    private override init() {
        super.init()
    }

    func present(
        selectionLimit: Int = maximumSelectionCount,
        completion: @escaping (Result<[GalleryPickedImage], Error>) -> Void
    ) {
        self.completion = completion

        Task { @MainActor in
            // Wait until Unity's current render frame completes before showing UIKit.
            try? await Task.sleep(nanoseconds: 150_000_000)
            #if canImport(UnityFramework)
            UnityRuntimeController.shared.prepareForNativeOverlay()
            #endif
            self.presentPicker(selectionLimit: selectionLimit)
        }
    }

    func pickImages(maxCount: Int = maximumSelectionCount) async throws -> [GalleryPickedImage] {
        let clampedLimit = min(max(maxCount, 1), Self.maximumSelectionCount)
        return try await withCheckedThrowingContinuation { continuation in
            present(selectionLimit: clampedLimit) { result in
                continuation.resume(with: result)
            }
        }
    }

    private func presentPicker(selectionLimit: Int) {
        var configuration = PHPickerConfiguration(photoLibrary: .shared())
        configuration.filter = .images
        configuration.selectionLimit = min(max(selectionLimit, 1), Self.maximumSelectionCount)

        let picker = PHPickerViewController(configuration: configuration)
        picker.delegate = self

        guard let presenter = Self.presentationViewController() else {
            resumeUnityIfNeeded()
            completion?(.failure(GalleryPickerError.presenterUnavailable))
            completion = nil
            return
        }

        presenter.present(picker, animated: true)
    }

    func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        picker.dismiss(animated: true) { [weak self] in
            Task { @MainActor in
                self?.resumeUnityIfNeeded()
            }
        }

        guard let completion else { return }
        self.completion = nil

        guard !results.isEmpty else {
            return
        }

        Task { @MainActor in
            do {
                let images = try await Self.loadImages(from: results)
                completion(.success(images))
            } catch {
                completion(.failure(error))
            }
        }
    }

    private static func loadImages(from results: [PHPickerResult]) async throws -> [GalleryPickedImage] {
        var pickedImages: [GalleryPickedImage] = []
        pickedImages.reserveCapacity(results.count)

        let formatter = DateFormatter()
        formatter.dateFormat = "yyyyMMdd-HHmmss"
        let timestamp = formatter.string(from: Date())

        for (index, result) in results.enumerated() {
            let provider = result.itemProvider
            guard provider.canLoadObject(ofClass: UIImage.self) else {
                throw GalleryPickerError.unsupportedAsset
            }

            let object: NSItemProviderReading? = try await withCheckedThrowingContinuation { continuation in
                provider.loadObject(ofClass: UIImage.self) { object, error in
                    if let error {
                        continuation.resume(throwing: error)
                        return
                    }

                    continuation.resume(returning: object)
                }
            }

            guard let image = object as? UIImage,
                  let data = jpegData(from: image) else {
                throw GalleryPickerError.encodingFailed
            }

            let filename = "gallery-\(timestamp)-\(index + 1).jpg"
            pickedImages.append(GalleryPickedImage(data: data, suggestedFilename: filename))
        }

        return pickedImages
    }

    private static func jpegData(from image: UIImage) -> Data? {
        let maxDimension: CGFloat = 2048
        let scaled = image.scaledToFit(maxDimension: maxDimension)
        return scaled.jpegData(compressionQuality: 0.92)
    }

    private func resumeUnityIfNeeded() {
        #if canImport(UnityFramework)
        UnityRuntimeController.shared.resumeAfterNativeOverlay()
        #endif
    }

    private static func presentationViewController() -> UIViewController? {
        #if canImport(UnityFramework)
        if let unityPresenter = UnityRuntimeController.shared.embeddedPresentationViewController {
            return topMostViewController(from: unityPresenter)
        }
        #endif

        return topViewController()
    }

    private static func topViewController() -> UIViewController? {
        let scenes = UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .filter { $0.activationState == .foregroundActive }

        let windows = scenes.flatMap(\.windows)
        guard let root = windows.first(where: \.isKeyWindow)?.rootViewController else {
            return nil
        }

        return topMostViewController(from: root)
    }

    private static func topMostViewController(from controller: UIViewController) -> UIViewController {
        if let presented = controller.presentedViewController {
            return topMostViewController(from: presented)
        }

        if let navigation = controller as? UINavigationController,
           let visible = navigation.visibleViewController {
            return topMostViewController(from: visible)
        }

        if let tab = controller as? UITabBarController,
           let selected = tab.selectedViewController {
            return topMostViewController(from: selected)
        }

        return controller
    }
}

enum GalleryPickerError: LocalizedError {
    case presenterUnavailable
    case unsupportedAsset
    case encodingFailed

    var errorDescription: String? {
        switch self {
        case .presenterUnavailable:
            return "Unable to open the photo library picker."
        case .unsupportedAsset:
            return "The selected item is not a supported image."
        case .encodingFailed:
            return "Unable to prepare the selected image for upload."
        }
    }
}

private extension UIImage {
    func scaledToFit(maxDimension: CGFloat) -> UIImage {
        let longestSide = max(size.width, size.height)
        guard longestSide > maxDimension, longestSide > 0 else {
            return self
        }

        let scale = maxDimension / longestSide
        let targetSize = CGSize(width: size.width * scale, height: size.height * scale)
        let renderer = UIGraphicsImageRenderer(size: targetSize)
        return renderer.image { _ in
            draw(in: CGRect(origin: .zero, size: targetSize))
        }
    }
}

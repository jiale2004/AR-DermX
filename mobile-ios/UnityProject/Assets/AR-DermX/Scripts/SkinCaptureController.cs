using System;
using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Drives the SkinScanScene UI, distance/lighting guidance, and JPEG capture
    /// handoff back to the Swift host application.
    /// </summary>
    public sealed class SkinCaptureController : MonoBehaviour
    {
        [SerializeField] private ARRaycastManager m_raycastManager;
        [SerializeField] private ARCameraManager m_cameraManager;
        [SerializeField] private AROcclusionManager m_occlusionManager;
        [SerializeField] private Camera m_captureCamera;
        [SerializeField] private TextMeshProUGUI m_distanceLabel;
        [SerializeField] private TextMeshProUGUI m_lightingLabel;
        [SerializeField] private Slider m_distanceSlider;
        [SerializeField] private Button m_captureButton;
        [SerializeField] private Button m_torchButton;
        [SerializeField] private Button m_galleryButton;
        [SerializeField] private Button m_cancelButton;

        private CaptureGuidancePayload m_guidance = CaptureGuidancePayload.CreateDefault();
        private ScanGuidanceUiMode m_uiMode = ScanGuidanceUiMode.Inactive;
        private bool m_isActive;
        private float m_lightingScore;
        private bool m_lightingAcceptable;
        private bool m_distanceAcceptable;
        private CameraTorchController m_torchController;
        private SkinDistanceEstimator m_distanceEstimator;
        private TextMeshProUGUI m_liveStatusLabel;
        private TextMeshProUGUI m_captureActionLabel;
        private Color m_captureButtonDefaultColor = new Color(0.67f, 0.53f, 0.43f, 0.96f);
        private bool m_captureButtonColorCached;
        private GameObject m_galleryButtonRoot;
        private GameObject m_disclaimerPanelRoot;
        private ARLiveScanManager m_liveScanManager;

        private void Awake()
        {
            AutoWireReferences();

            if (m_cameraManager != null)
            {
                m_cameraManager.frameReceived += OnCameraFrameReceived;
            }

            m_torchController = new CameraTorchController(m_cameraManager);
            WireButtonHandlers();
            ConfigureDistanceIndicator();
            EnsureDistanceEstimator();
        }

        private void Start()
        {
            NotifyPresentationApplied();
        }

        private static void ConfigureDistanceIndicator()
        {
            var slider = ScanSceneUiLookup.FindComponent<Slider>("Distance_Slider");
            if (slider == null)
            {
                return;
            }

            slider.interactable = false;
            slider.transition = Selectable.Transition.None;
        }

        private void AutoWireReferences()
        {
            if (m_raycastManager == null)
            {
                m_raycastManager = FindAnyObjectByType<ARRaycastManager>();
            }

            if (m_cameraManager == null)
            {
                m_cameraManager = FindAnyObjectByType<ARCameraManager>();
            }

            if (m_occlusionManager == null && m_cameraManager != null)
            {
                m_occlusionManager = m_cameraManager.GetComponent<AROcclusionManager>();
            }

            if (m_captureCamera == null)
            {
                m_captureCamera = Camera.main;
            }

            if (m_distanceLabel == null)
            {
                m_distanceLabel = FindUiComponent<TextMeshProUGUI>("Distance Label");
            }

            if (m_lightingLabel == null)
            {
                m_lightingLabel = FindUiComponent<TextMeshProUGUI>("Lighting Label");
            }

            if (m_distanceSlider == null)
            {
                m_distanceSlider = FindUiComponent<Slider>("Distance_Slider");
            }

            if (m_captureButton == null)
            {
                m_captureButton = FindUiComponent<Button>("Capture");
            }

            if (m_torchButton == null)
            {
                m_torchButton = FindUiComponent<Button>("TorchButton");
            }

            if (m_galleryButton == null)
            {
                m_galleryButton = FindUiComponent<Button>("GalleryButton");
            }

            if (m_cancelButton == null)
            {
                m_cancelButton = FindUiComponent<Button>("Cancel");
            }
        }

        private void EnsureDistanceEstimator()
        {
            m_distanceEstimator = new SkinDistanceEstimator(
                m_raycastManager,
                m_occlusionManager,
                m_captureCamera);
        }

        private static T FindUiComponent<T>(string objectName) where T : Component
        {
            return ScanSceneUiLookup.FindComponent<T>(objectName);
        }

        private void OnDestroy()
        {
            if (m_cameraManager != null)
            {
                m_cameraManager.frameReceived -= OnCameraFrameReceived;
            }
        }

        public void BeginCapture(CaptureGuidancePayload guidance)
        {
            ApplyGuidanceSession(guidance, ScanGuidanceUiMode.StaticCapture);
            ScanTargetingFrame.Instance?.SetFrameChromeVisible(true);
            ConfigureUiForMode(ScanGuidanceUiMode.StaticCapture);
            SetCaptureEnabled(true);

            if (m_cancelButton == null || m_captureButton == null)
            {
                Debug.LogWarning(
                    "[SkinCaptureController] ScanGuidanceUI buttons were not wired. " +
                    "Check that Capture and Cancel exist under ScanGuidanceUI.");
            }
        }

        /// <summary>
        /// Activates the shared AR guidance overlay for continuous live inference.
        /// </summary>
        public void BeginLiveGuidance(CaptureGuidancePayload guidance)
        {
            ApplyGuidanceSession(guidance, ScanGuidanceUiMode.LiveScan);
            m_liveScanManager = FindAnyObjectByType<ARLiveScanManager>();
            ConfigureUiForMode(ScanGuidanceUiMode.LiveScan);
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
            ScanTargetingFrame.Instance?.SetFrameChromeVisible(false);
            EnsureLiveDetectionOverlay()?.Clear();
            SetCaptureEnabled(true);
            SetLiveScanStatus("Scanning...");
        }

        /// <summary>
        /// Stops distance/lighting guidance and restores static capture controls.
        /// </summary>
        public void EndGuidance()
        {
            if (m_uiMode == ScanGuidanceUiMode.Inactive)
            {
                return;
            }

            m_isActive = false;
            m_uiMode = ScanGuidanceUiMode.Inactive;
            m_torchController?.SetEnabled(false);
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
            ScanTargetingFrame.Instance?.SetFrameChromeVisible(true);
            EnsureLiveDetectionOverlay()?.Clear();
            SetCaptureEnabled(false);
            ConfigureUiForMode(ScanGuidanceUiMode.Inactive);
        }

        public void SetLiveScanStatus(string message)
        {
            EnsureLiveStatusLabel();
            if (m_liveStatusLabel == null)
            {
                return;
            }

            m_liveStatusLabel.text = message ?? string.Empty;
            m_liveStatusLabel.gameObject.SetActive(true);
        }

        public void ShowLatestLiveResult(LiveScanResult result)
        {
            if (result == null)
            {
                EnsureLiveDetectionOverlay()?.Clear();
                SetLiveScanStatus("Scanning...");
                return;
            }

            var overlay = EnsureLiveDetectionOverlay();
            if (result.Detections.Count > 0)
            {
                overlay?.ShowDetections(result.Detections);
            }
            else
            {
                overlay?.ShowPredictions(result.TopPredictions);
            }

            if (result.TopPredictions.Count > 1)
            {
                SetLiveScanStatus($"Scanning... → {result.TopPredictions.Count} possible findings");
                return;
            }

            SetLiveScanStatus($"Scanning... → {result.PredictedClass}: {result.ConfidencePercent:F0}%");
        }

        private LiveDetectionOverlay EnsureLiveDetectionOverlay()
        {
            var canvasRoot = ScanSceneUiLookup.Find("ScanGuidanceUI")?.GetComponent<RectTransform>();
            if (canvasRoot == null)
            {
                return null;
            }

            return LiveDetectionOverlay.EnsureOnCanvas(canvasRoot);
        }

        public void NotifyPresentationApplied()
        {
            m_galleryButton = null;
            m_galleryButtonRoot = null;
            AutoWireReferences();
            WireButtonHandlers();
            ApplyGalleryAndDisclaimerVisibility(m_uiMode);
            ApplyModeSpecificChrome(m_uiMode);
        }

        private void ApplyGuidanceSession(CaptureGuidancePayload guidance, ScanGuidanceUiMode mode)
        {
            AutoWireReferences();
            WireButtonHandlers();
            CacheOptionalUiRoots();

            m_guidance = guidance ?? CaptureGuidancePayload.CreateDefault();
            m_uiMode = mode;
            m_isActive = true;
            m_lightingAcceptable = false;
            m_distanceAcceptable = false;
            m_distanceEstimator?.Reset();
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(true);

            if (m_cameraManager != null)
            {
                m_cameraManager.requestedLightEstimation = LightEstimation.AmbientIntensity;
            }

            if (m_occlusionManager != null)
            {
                m_occlusionManager.enabled = true;
                m_occlusionManager.requestedEnvironmentDepthMode = EnvironmentDepthMode.Fastest;
            }

            if (m_guidance.enableTorchOnLaunch)
            {
                m_torchController?.SetEnabled(true);
            }
        }

        private void CacheOptionalUiRoots()
        {
            if (m_galleryButtonRoot == null)
            {
                m_galleryButtonRoot = ScanSceneUiLookup.Find("GalleryButton");
            }

            if (m_disclaimerPanelRoot == null)
            {
                m_disclaimerPanelRoot = ScanSceneUiLookup.Find("DisclaimerPanel");
            }
        }

        private void ConfigureUiForMode(ScanGuidanceUiMode mode)
        {
            ScanCaptureUiStyler.SetPresentationMode(mode);

            var styler = ScanSceneUiLookup.Find("ScanGuidanceUI")?.GetComponent<ScanCaptureUiStyler>();
            if (styler != null && mode != ScanGuidanceUiMode.Inactive)
            {
                styler.Apply();
                ApplyGalleryAndDisclaimerVisibility(mode);
                ApplyModeSpecificChrome(mode);
                if (mode == ScanGuidanceUiMode.LiveScan)
                {
                    SetCaptureEnabled(true);
                    RaiseInteractiveButtons();
                }

                return;
            }

            ApplyGalleryAndDisclaimerVisibility(mode);
            ApplyModeSpecificChrome(mode);
        }

        private void ApplyGalleryAndDisclaimerVisibility(ScanGuidanceUiMode mode)
        {
            CacheOptionalUiRoots();

            if (m_galleryButtonRoot != null)
            {
                m_galleryButtonRoot.SetActive(mode == ScanGuidanceUiMode.StaticCapture);
            }

            if (m_disclaimerPanelRoot != null)
            {
                m_disclaimerPanelRoot.SetActive(mode == ScanGuidanceUiMode.StaticCapture);
            }
        }

        private void ApplyModeSpecificChrome(ScanGuidanceUiMode mode)
        {
            if (mode == ScanGuidanceUiMode.LiveScan)
            {
                ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
                ScanTargetingFrame.Instance?.SetFrameChromeVisible(false);
                EnsureLiveStatusLabel();
                ConfigureCaptureButtonAsStopSave();
                if (m_captureButton != null)
                {
                    m_captureButton.interactable = true;
                }

                RaiseInteractiveButtons();
                return;
            }

            HideLiveStatusLabel();
            RestoreCaptureButtonAppearance();
        }

        private void EnsureLiveStatusLabel()
        {
            if (m_liveStatusLabel != null)
            {
                return;
            }

            var guidanceRoot = ScanSceneUiLookup.Find("ScanGuidanceUI")?.transform;
            if (guidanceRoot == null)
            {
                return;
            }

            var labelObject = new GameObject(
                "LiveScanStatusLabel",
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(TextMeshProUGUI));
            labelObject.transform.SetParent(guidanceRoot, false);
            labelObject.layer = LayerMask.NameToLayer("UI");

            var rect = labelObject.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0.5f, 0f);
            rect.anchorMax = new Vector2(0.5f, 0f);
            rect.pivot = new Vector2(0.5f, 0f);
            rect.anchoredPosition = new Vector2(0f, 320f);
            rect.sizeDelta = new Vector2(960f, 96f);

            m_liveStatusLabel = labelObject.GetComponent<TextMeshProUGUI>();
            m_liveStatusLabel.fontSize = 34f;
            m_liveStatusLabel.fontStyle = FontStyles.Bold;
            m_liveStatusLabel.alignment = TextAlignmentOptions.Center;
            m_liveStatusLabel.color = Color.white;
            m_liveStatusLabel.enableWordWrapping = true;
            m_liveStatusLabel.raycastTarget = false;

            var outline = labelObject.AddComponent<Outline>();
            outline.effectColor = new Color(0f, 0f, 0f, 0.85f);
            outline.effectDistance = new Vector2(2f, -2f);
        }

        private void HideLiveStatusLabel()
        {
            if (m_liveStatusLabel != null)
            {
                m_liveStatusLabel.gameObject.SetActive(false);
            }
        }

        private void RaiseInteractiveButtons()
        {
            RaiseButton("TorchButton");
            RaiseButton("Cancel");
            RaiseButton("Capture");
        }

        private static void RaiseButton(string objectName)
        {
            var buttonObject = ScanSceneUiLookup.Find(objectName);
            if (buttonObject != null)
            {
                buttonObject.transform.SetAsLastSibling();
            }
        }

        private void ConfigureCaptureButtonAsStopSave()
        {
            if (m_captureButton == null)
            {
                return;
            }

            var image = m_captureButton.GetComponent<Image>();
            if (image != null)
            {
                if (!m_captureButtonColorCached)
                {
                    m_captureButtonDefaultColor = image.color;
                    m_captureButtonColorCached = true;
                }

                image.color = new Color(0.78f, 0.27f, 0.27f, 0.96f);
            }

            var icon = m_captureButton.transform.Find("CaptureIcon")?.GetComponent<Image>();
            if (icon != null)
            {
                icon.enabled = false;
            }

            var actionLabel = GetOrCreateCaptureActionLabel();
            actionLabel.text = "Stop & Save";
            actionLabel.gameObject.SetActive(true);
        }

        private void RestoreCaptureButtonAppearance()
        {
            if (m_captureButton == null)
            {
                return;
            }

            var image = m_captureButton.GetComponent<Image>();
            if (image != null && m_captureButtonColorCached)
            {
                image.color = m_captureButtonDefaultColor;
            }

            var icon = m_captureButton.transform.Find("CaptureIcon")?.GetComponent<Image>();
            if (icon != null)
            {
                icon.enabled = true;
            }

            if (m_captureActionLabel != null)
            {
                m_captureActionLabel.gameObject.SetActive(false);
            }
        }

        private TextMeshProUGUI GetOrCreateCaptureActionLabel()
        {
            if (m_captureActionLabel != null)
            {
                return m_captureActionLabel;
            }

            var labelObject = new GameObject(
                "CaptureActionLabel",
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(TextMeshProUGUI));
            labelObject.transform.SetParent(m_captureButton.transform, false);
            labelObject.layer = LayerMask.NameToLayer("UI");

            var rect = labelObject.GetComponent<RectTransform>();
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = new Vector2(12f, 12f);
            rect.offsetMax = new Vector2(-12f, -12f);

            m_captureActionLabel = labelObject.GetComponent<TextMeshProUGUI>();
            m_captureActionLabel.fontSize = 24f;
            m_captureActionLabel.fontStyle = FontStyles.Bold;
            m_captureActionLabel.alignment = TextAlignmentOptions.Center;
            m_captureActionLabel.color = Color.white;
            m_captureActionLabel.enableWordWrapping = true;
            m_captureActionLabel.raycastTarget = false;
            return m_captureActionLabel;
        }

        private void Update()
        {
            if (!m_isActive)
            {
                return;
            }

            UpdateCaptureAvailability();
        }

        private void UpdateCaptureAvailability()
        {
            if (m_uiMode == ScanGuidanceUiMode.LiveScan)
            {
                SetCaptureEnabled(true);
                return;
            }

            SetCaptureEnabled(m_isActive);
        }

        private void OnCameraFrameReceived(ARCameraFrameEventArgs args)
        {
            if (!m_isActive)
            {
                return;
            }

            m_lightingScore = ResolveLightingScore(args.lightEstimation);
            m_lightingAcceptable = m_lightingScore <= 0f ||
                                   m_lightingScore >= m_guidance.minimumLightingScore ||
                                   (m_torchController != null && m_torchController.IsEnabled);
            UpdateLightingLabel(m_lightingAcceptable, m_lightingScore);
            UpdateDistanceGuidance();
        }

        private static float ResolveLightingScore(in ARLightEstimationData lightEstimation)
        {
            if (lightEstimation.averageBrightness.HasValue)
            {
                return Mathf.Clamp01(lightEstimation.averageBrightness.Value);
            }

            if (lightEstimation.averageIntensityInLumens.HasValue)
            {
                return Mathf.Clamp01(lightEstimation.averageIntensityInLumens.Value / 1000f);
            }

            if (lightEstimation.mainLightIntensityLumens.HasValue)
            {
                return Mathf.Clamp01(lightEstimation.mainLightIntensityLumens.Value / 1000f);
            }

            return 0f;
        }

        private void WireButtonHandlers()
        {
            m_captureButton = FindUiComponent<Button>("Capture");
            m_torchButton = FindUiComponent<Button>("TorchButton");
            m_galleryButton = FindUiComponent<Button>("GalleryButton");
            m_cancelButton = FindUiComponent<Button>("Cancel");

            if (m_captureButton != null)
            {
                m_captureButton.onClick.RemoveListener(OnCapturePressed);
                m_captureButton.onClick.AddListener(OnCapturePressed);
            }

            if (m_torchButton != null)
            {
                m_torchButton.onClick.RemoveListener(OnTorchPressed);
                m_torchButton.onClick.AddListener(OnTorchPressed);
            }

            if (m_galleryButton != null)
            {
                m_galleryButton.onClick.RemoveListener(OnGalleryPressed);
                m_galleryButton.onClick.AddListener(OnGalleryPressed);
            }

            if (m_cancelButton != null)
            {
                m_cancelButton.onClick.RemoveListener(OnCancelPressed);
                m_cancelButton.onClick.AddListener(OnCancelPressed);
            }
        }

        private void OnCapturePressed()
        {
            if (m_uiMode == ScanGuidanceUiMode.LiveScan)
            {
                if (m_liveScanManager == null)
                {
                    m_liveScanManager = FindAnyObjectByType<ARLiveScanManager>();
                }

                if (m_liveScanManager == null)
                {
                    Debug.LogWarning("[SkinCaptureController] Stop & Save pressed but ARLiveScanManager was not found.");
                    return;
                }

                m_liveScanManager.RequestStopAndSave();
                return;
            }

            if (!m_isActive || m_captureButton == null || !m_captureButton.interactable)
            {
                return;
            }

            StartCoroutine(CaptureFrameCoroutine());
        }

        private void OnCancelPressed()
        {
            if (m_uiMode == ScanGuidanceUiMode.LiveScan)
            {
                var liveManager = FindAnyObjectByType<ARLiveScanManager>();
                liveManager?.StopLiveScanWithoutSave();
                ARModeSelector.Instance?.ReturnToModeSelection();
                return;
            }

            EndCaptureSession();
            NativeCaptureBridge.DeliverCancel();
        }

        private void OnTorchPressed()
        {
            if (m_torchController == null)
            {
                Debug.LogWarning("[SkinCaptureController] Torch requested but CameraTorchController is unavailable.");
                return;
            }

            m_torchController.Toggle();
        }

        private void OnGalleryPressed()
        {
            if (!m_isActive || m_uiMode != ScanGuidanceUiMode.StaticCapture)
            {
                return;
            }

            if (m_galleryButton == null)
            {
                WireButtonHandlers();
            }

            StartCoroutine(RequestGalleryPickerCoroutine());
        }

        private IEnumerator RequestGalleryPickerCoroutine()
        {
            yield return new WaitForEndOfFrame();
            yield return null;
            NativeCaptureBridge.RequestGalleryPicker();
        }

        private void EndCaptureSession()
        {
            m_isActive = false;
            m_uiMode = ScanGuidanceUiMode.Inactive;
            SetCaptureEnabled(false);
            m_torchController?.SetEnabled(false);
            ConfigureUiForMode(ScanGuidanceUiMode.Inactive);
        }

        private void UpdateDistanceGuidance()
        {
            if (m_distanceEstimator == null)
            {
                EnsureDistanceEstimator();
            }

            if (m_distanceEstimator == null)
            {
                m_distanceAcceptable = false;
                UpdateDistanceLabel(false, 0f);
                return;
            }

            var samplePoint = ResolveDistanceSamplePoint();
            if (!m_distanceEstimator.TryGetDistanceCm(samplePoint, out var distanceCm))
            {
                m_distanceAcceptable = false;
                UpdateDistanceLabel(
                    false,
                    0f,
                    "Center skin in frame");
                return;
            }

            m_distanceAcceptable = distanceCm >= m_guidance.minDistanceCm &&
                                   distanceCm <= m_guidance.maxDistanceCm;
            UpdateDistanceLabel(m_distanceAcceptable, distanceCm);
        }

        private Vector2 ResolveDistanceSamplePoint()
        {
            if (m_uiMode == ScanGuidanceUiMode.LiveScan)
            {
                return new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
            }

            var frame = ScanTargetingFrame.Instance;
            if (frame != null)
            {
                return frame.GetFrameCenterScreenPoint();
            }

            return new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
        }

        private void UpdateDistanceLabel(bool inRange, float distanceCm, string fallbackMessage = null)
        {
            if (m_distanceLabel == null)
            {
                return;
            }

            if (distanceCm <= 0f || distanceCm > 100f)
            {
                m_distanceLabel.text = string.IsNullOrWhiteSpace(fallbackMessage)
                    ? "Point camera at skin"
                    : fallbackMessage;
                if (m_distanceSlider != null)
                {
                    m_distanceSlider.value = inRange ? 1f : 0.35f;
                }

                return;
            }

            m_distanceLabel.text = inRange
                ? $"Distance OK ({distanceCm:F0} cm)"
                : $"Move to {m_guidance.minDistanceCm:F0}-{m_guidance.maxDistanceCm:F0} cm (now {distanceCm:F0} cm)";

            if (m_distanceSlider != null)
            {
                m_distanceSlider.value = Mathf.InverseLerp(
                    m_guidance.minDistanceCm,
                    m_guidance.maxDistanceCm,
                    distanceCm);
            }
        }

        private void UpdateLightingLabel(bool acceptable, float score)
        {
            if (m_lightingLabel == null)
            {
                return;
            }

            if (score <= 0f)
            {
                m_lightingLabel.text = acceptable
                    ? "Lighting OK"
                    : "Move to brighter light or use torch";
                return;
            }

            m_lightingLabel.text = acceptable
                ? $"Lighting OK ({score:F2})"
                : $"Improve lighting ({score:F2}) or use torch";
        }

        private void SetCaptureEnabled(bool enabled)
        {
            if (m_captureButton != null)
            {
                m_captureButton.interactable = enabled;
            }
        }

        private IEnumerator CaptureFrameCoroutine()
        {
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
            yield return new WaitForEndOfFrame();

            if (m_captureCamera == null)
            {
                NativeCaptureBridge.DeliverCancel();
                yield break;
            }

            var captureRect = ResolveCaptureRect();
            var width = Mathf.RoundToInt(captureRect.width);
            var height = Mathf.RoundToInt(captureRect.height);
            if (width <= 0 || height <= 0)
            {
                NativeCaptureBridge.DeliverCancel();
                yield break;
            }

            var texture = new Texture2D(width, height, TextureFormat.RGB24, false);
            texture.ReadPixels(captureRect, 0, 0);
            texture.Apply();

            var jpegData = texture.EncodeToJPG(92);
            Destroy(texture);

            if (jpegData == null || jpegData.Length == 0)
            {
                NativeCaptureBridge.DeliverCancel();
                yield break;
            }

            var filename = $"scan-{DateTime.UtcNow:yyyyMMdd-HHmmss}.jpg";
            EndCaptureSession();
            NativeCaptureBridge.DeliverCapture(jpegData, filename);
        }

        private static Rect ResolveCaptureRect()
        {
            var frame = ScanTargetingFrame.Instance;
            if (frame != null)
            {
                return frame.GetFrameScreenRect();
            }

            return new Rect(0f, 0f, Screen.width, Screen.height);
        }
    }
}

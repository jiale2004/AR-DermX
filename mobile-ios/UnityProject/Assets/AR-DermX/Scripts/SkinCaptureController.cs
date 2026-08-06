using System;
using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Drives the SkinScanScene UI, soft lighting/distance reminders,
    /// and JPEG capture handoff back to the Swift host application.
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
        private CaptureConditionReminderPopup m_conditionReminderPopup;
        private TextMeshProUGUI m_liveStatusLabel;
        private GameObject m_galleryButtonRoot;
        private GameObject m_disclaimerPanelRoot;
        private ARLiveScanManager m_liveScanManager;
        /// <summary>Keep last YOLO box across this many consecutive empty polls (~2 s each).</summary>
        private const int LiveDetectionStickyEmptyPolls = 3;
        private LiveDetectionItem m_stickyDetection;
        private int m_stickyEmptyPollCount;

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
            // Lighting/distance are soft reminders only; Capture stays available.
            SetCaptureEnabled(true);
            EnsureConditionReminderPopup();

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
            ClearStickyDetection();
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
            m_conditionReminderPopup?.Hide();
            m_torchController?.SetEnabled(false);
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
            ScanTargetingFrame.Instance?.SetFrameChromeVisible(true);
            ClearStickyDetection();
            EnsureLiveDetectionOverlay()?.Clear();
            SetCaptureEnabled(false);
            ConfigureUiForMode(ScanGuidanceUiMode.Inactive);
        }

        public void SetLiveScanStatus(string message)
        {
            EnsureLiveStatusLabel();
            PositionLiveStatusLabelAboveDistanceGuidance();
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
                ClearStickyDetection();
                EnsureLiveDetectionOverlay()?.Clear();
                SetLiveScanStatus("Scanning...");
                return;
            }

            var overlay = EnsureLiveDetectionOverlay();
            var displayDetection = PrepareDetectionForDisplay(result);
            if (displayDetection != null)
            {
                m_stickyDetection = displayDetection;
                m_stickyEmptyPollCount = 0;
                overlay?.ShowDetections(new[] { displayDetection });
            }
            else if (m_stickyDetection != null
                     && m_stickyEmptyPollCount < LiveDetectionStickyEmptyPolls)
            {
                m_stickyEmptyPollCount++;
                overlay?.ShowDetections(new[] { m_stickyDetection });
            }
            else
            {
                ClearStickyDetection();
                overlay?.Clear();
            }

            SetLiveScanStatus(
                $"Scanning... → Full image: {result.PredictedClass} {result.ConfidencePercent:F0}%");
        }

        private void ClearStickyDetection()
        {
            m_stickyDetection = null;
            m_stickyEmptyPollCount = 0;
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
                m_disclaimerPanelRoot.SetActive(
                    mode == ScanGuidanceUiMode.StaticCapture ||
                    mode == ScanGuidanceUiMode.LiveScan);
            }
        }

        private void ApplyModeSpecificChrome(ScanGuidanceUiMode mode)
        {
            if (mode == ScanGuidanceUiMode.LiveScan)
            {
                ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);
                ScanTargetingFrame.Instance?.SetFrameChromeVisible(false);
                EnsureLiveStatusLabel();
                PositionLiveStatusLabelAboveDistanceGuidance();
                if (m_captureButton != null)
                {
                    m_captureButton.interactable = true;
                }

                RaiseInteractiveButtons(includeGallery: false);
                return;
            }

            if (mode == ScanGuidanceUiMode.StaticCapture)
            {
                RaiseInteractiveButtons(includeGallery: true);
                SetCaptureEnabled(true);
            }

            HideLiveStatusLabel();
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
            rect.anchoredPosition = new Vector2(0f, ScanCaptureUiStyler.LiveScanStatusBottomOffset);
            rect.sizeDelta = new Vector2(920f, 72f);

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

        private static void PositionLiveStatusLabelAboveDistanceGuidance()
        {
            var statusObject = ScanSceneUiLookup.Find("LiveScanStatusLabel");
            if (statusObject == null)
            {
                return;
            }

            var rect = statusObject.GetComponent<RectTransform>();
            if (rect == null)
            {
                return;
            }

            rect.anchorMin = new Vector2(0.5f, 0f);
            rect.anchorMax = new Vector2(0.5f, 0f);
            rect.pivot = new Vector2(0.5f, 0f);
            rect.anchoredPosition = new Vector2(0f, ScanCaptureUiStyler.LiveScanStatusBottomOffset);
        }

        private void RaiseInteractiveButtons(bool includeGallery = false)
        {
            if (includeGallery)
            {
                RaiseButton("GalleryButton");
            }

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

        private static LiveDetectionItem PrepareDetectionForDisplay(LiveScanResult result)
        {
            if (result?.Detections == null || result.Detections.Count == 0)
            {
                return null;
            }

            for (var i = 0; i < result.Detections.Count; i++)
            {
                var detection = result.Detections[i];
                if (detection == null || !detection.HasValidBox)
                {
                    continue;
                }

                return detection.ClampedForDisplay();
            }

            return null;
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

            // Lighting/distance no longer disable Capture; only session activity does.
            var reminderOpen = m_conditionReminderPopup != null && m_conditionReminderPopup.IsVisible;
            SetCaptureEnabled(m_isActive && !reminderOpen);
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
                if (m_captureButton == null)
                {
                    WireButtonHandlers();
                }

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

            if (m_conditionReminderPopup != null && m_conditionReminderPopup.IsVisible)
            {
                return;
            }

            if (!m_lightingAcceptable || !m_distanceAcceptable)
            {
                ShowLightingDistanceReminderThenCapture();
                return;
            }

            StartCoroutine(CaptureFrameCoroutine());
        }

        private void ShowLightingDistanceReminderThenCapture()
        {
            var popup = EnsureConditionReminderPopup();
            if (popup == null)
            {
                StartCoroutine(CaptureFrameCoroutine());
                return;
            }

            SetCaptureEnabled(false);
            popup.ShowReminder(
                "Capture Tip",
                BuildLightingDistanceReminderMessage(),
                "Continue",
                () =>
                {
                    if (!m_isActive || m_uiMode != ScanGuidanceUiMode.StaticCapture)
                    {
                        return;
                    }

                    SetCaptureEnabled(true);
                    StartCoroutine(CaptureFrameCoroutine());
                },
                "Cancel",
                () => SetCaptureEnabled(m_isActive));
        }

        private string BuildLightingDistanceReminderMessage()
        {
            var parts = new List<string>();
            if (!m_lightingAcceptable)
            {
                parts.Add("Lighting looks low — move to brighter light or turn on the torch.");
            }

            if (!m_distanceAcceptable)
            {
                parts.Add(
                    $"Try holding the phone about {m_guidance.minDistanceCm:F0}-{m_guidance.maxDistanceCm:F0} cm from the skin.");
            }

            parts.Add("You can continue anyway if you still want to capture.");
            return string.Join("\n\n", parts);
        }

        private CaptureConditionReminderPopup EnsureConditionReminderPopup()
        {
            if (m_conditionReminderPopup != null)
            {
                return m_conditionReminderPopup;
            }

            var canvasRoot = ScanSceneUiLookup.Find("ScanGuidanceUI")?.transform;
            if (canvasRoot == null && m_captureButton != null)
            {
                canvasRoot = m_captureButton.GetComponentInParent<Canvas>()?.transform;
            }

            m_conditionReminderPopup = CaptureConditionReminderPopup.EnsureOnCanvas(canvasRoot);
            return m_conditionReminderPopup;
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
            m_conditionReminderPopup?.Hide();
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
                : $"Tip: {m_guidance.minDistanceCm:F0}-{m_guidance.maxDistanceCm:F0} cm works best (now {distanceCm:F0} cm)";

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
                    : "Tip: brighter light or torch helps";
                return;
            }

            m_lightingLabel.text = acceptable
                ? $"Lighting OK ({score:F2})"
                : $"Tip: improve lighting ({score:F2}) or use torch";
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

            // Focus Laplacian gate disabled (owner UX request, 20 Jul 2026).
            // CaptureImageQualityAssessor remains available if focus gating is re-enabled later.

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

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
    /// Drives the SkinScanScene UI, distance/lighting guidance, and JPEG capture
    /// handoff back to the Swift host application.
    /// </summary>
    public sealed class SkinCaptureController : MonoBehaviour
    {
        [SerializeField] private ARRaycastManager m_raycastManager;
        [SerializeField] private ARCameraManager m_cameraManager;
        [SerializeField] private Camera m_captureCamera;
        [SerializeField] private TextMeshProUGUI m_distanceLabel;
        [SerializeField] private TextMeshProUGUI m_lightingLabel;
        [SerializeField] private Slider m_distanceSlider;
        [SerializeField] private Button m_captureButton;
        [SerializeField] private Button m_torchButton;
        [SerializeField] private Button m_galleryButton;
        [SerializeField] private Button m_cancelButton;

        private CaptureGuidancePayload m_guidance = CaptureGuidancePayload.CreateDefault();
        private bool m_isActive;
        private float m_lightingScore;
        private bool m_lightingAcceptable;
        private bool m_distanceAcceptable;
        private CameraTorchController m_torchController;
        private float m_activeElapsedSeconds;
        private readonly List<ARRaycastHit> m_hits = new List<ARRaycastHit>();

        private static readonly TrackableType s_distanceRaycastTypes =
            TrackableType.PlaneWithinPolygon |
            TrackableType.FeaturePoint |
            TrackableType.PlaneEstimated;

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
        }

        private void Start()
        {
            EnsureGalleryButtonWired();
        }

        private static void ConfigureDistanceIndicator()
        {
            var slider = GameObject.Find("Distance_Slider")?.GetComponent<Slider>();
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

        private static T FindUiComponent<T>(string objectName) where T : Component
        {
            var target = GameObject.Find(objectName);
            return target != null ? target.GetComponent<T>() : null;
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
            m_guidance = guidance ?? CaptureGuidancePayload.CreateDefault();
            m_isActive = true;
            m_activeElapsedSeconds = 0f;
            m_lightingAcceptable = false;
            m_distanceAcceptable = false;
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(true);
            SetCaptureEnabled(true);

            if (m_cameraManager != null)
            {
                m_cameraManager.requestedLightEstimation = LightEstimation.AmbientIntensity;
            }

            if (m_guidance.enableTorchOnLaunch)
            {
                m_torchController?.SetEnabled(true);
            }
        }

        private void Update()
        {
            if (!m_isActive)
            {
                return;
            }

            m_activeElapsedSeconds += Time.deltaTime;
            UpdateDistanceGuidance();
            UpdateCaptureAvailability();
        }

        private void UpdateCaptureAvailability()
        {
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
        }

        private static float ResolveLightingScore(in ARLightEstimationData lightEstimation)
        {
            if (lightEstimation.averageBrightness.HasValue)
            {
                return Mathf.Clamp01(lightEstimation.averageBrightness.Value);
            }

            if (lightEstimation.averageIntensityInLumens.HasValue)
            {
                // Typical indoor ambient estimates are a few hundred lumens.
                return Mathf.Clamp01(lightEstimation.averageIntensityInLumens.Value / 1000f);
            }

            if (lightEstimation.mainLightIntensityLumens.HasValue)
            {
                return Mathf.Clamp01(lightEstimation.mainLightIntensityLumens.Value / 1000f);
            }

            return 0f;
        }

        private void EnsureGalleryButtonWired()
        {
            if (m_galleryButton != null)
            {
                return;
            }

            m_galleryButton = FindUiComponent<Button>("GalleryButton");
            if (m_galleryButton != null)
            {
                m_galleryButton.onClick.AddListener(OnGalleryPressed);
            }
        }

        private void WireButtonHandlers()
        {
            if (m_captureButton != null)
            {
                m_captureButton.onClick.AddListener(OnCapturePressed);
            }

            if (m_torchButton != null)
            {
                m_torchButton.onClick.AddListener(OnTorchPressed);
            }

            if (m_galleryButton != null)
            {
                m_galleryButton.onClick.AddListener(OnGalleryPressed);
            }

            if (m_cancelButton != null)
            {
                m_cancelButton.onClick.AddListener(OnCancelPressed);
            }
        }

        private void OnCapturePressed()
        {
            if (!m_isActive || m_captureButton == null || !m_captureButton.interactable)
            {
                return;
            }

            StartCoroutine(CaptureFrameCoroutine());
        }

        private void OnCancelPressed()
        {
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
            if (!m_isActive)
            {
                return;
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
            SetCaptureEnabled(false);
            m_torchController?.SetEnabled(false);
        }

        private void UpdateDistanceGuidance()
        {
            if (m_raycastManager == null)
            {
                m_distanceAcceptable = false;
                UpdateDistanceLabel(false, 0f);
                return;
            }

            var samplePoints = ResolveDistanceSamplePoints();
            var distancesCm = new List<float>(samplePoints.Count);

            foreach (var samplePoint in samplePoints)
            {
                m_hits.Clear();
                if (m_raycastManager.Raycast(samplePoint, m_hits, s_distanceRaycastTypes))
                {
                    distancesCm.Add(m_hits[0].distance * 100f);
                }
            }

            if (distancesCm.Count == 0)
            {
                m_distanceAcceptable = false;
                UpdateDistanceLabel(
                    false,
                    0f,
                    "Center skin in frame");
                return;
            }

            distancesCm.Sort();
            var distanceCm = distancesCm[distancesCm.Count / 2];
            m_distanceAcceptable = distanceCm >= m_guidance.minDistanceCm &&
                                   distanceCm <= m_guidance.maxDistanceCm;
            UpdateDistanceLabel(m_distanceAcceptable, distanceCm);
        }

        private List<Vector2> ResolveDistanceSamplePoints()
        {
            var frame = ScanTargetingFrame.Instance;
            if (frame == null)
            {
                return new List<Vector2>
                {
                    new Vector2(Screen.width * 0.5f, Screen.height * 0.5f)
                };
            }

            return new List<Vector2>(frame.GetDistanceSamplePoints());
        }

        private void UpdateDistanceLabel(bool inRange, float distanceCm, string fallbackMessage = null)
        {
            if (m_distanceLabel == null)
            {
                return;
            }

            if (distanceCm <= 0f)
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

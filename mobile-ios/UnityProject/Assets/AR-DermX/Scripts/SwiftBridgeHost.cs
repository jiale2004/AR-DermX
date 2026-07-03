using System;
using System.Collections;
using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Receives messages from the Swift host via UnitySendMessage and forwards
    /// capture guidance to the active skin-scan controller.
    /// </summary>
    public sealed class SwiftBridgeHost : MonoBehaviour
    {
        public const string GameObjectName = "SwiftBridgeHost";

        private static SwiftBridgeHost s_instance;

        private CaptureGuidancePayload m_guidance;
        private LiveScanNetworkConfig m_networkConfig = new LiveScanNetworkConfig();
        private SkinCaptureController m_captureController;
        private bool m_captureEnvironmentReady;

        public static SwiftBridgeHost Instance => s_instance;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void EnsureHostExists()
        {
            if (s_instance != null)
            {
                return;
            }

            var hostObject = new GameObject(GameObjectName);
            s_instance = hostObject.AddComponent<SwiftBridgeHost>();
            DontDestroyOnLoad(hostObject);
        }

        private void Awake()
        {
            if (s_instance != null && s_instance != this)
            {
                Destroy(gameObject);
                return;
            }

            s_instance = this;
            DontDestroyOnLoad(gameObject);
        }

        public void ApplyGuidance(string json)
        {
            if (string.IsNullOrWhiteSpace(json))
            {
                m_guidance = CaptureGuidancePayload.CreateDefault();
                return;
            }

            try
            {
                m_guidance = JsonUtility.FromJson<CaptureGuidancePayload>(json);
            }
            catch (Exception exception)
            {
                Debug.LogWarning($"[SwiftBridgeHost] Invalid guidance JSON: {exception.Message}");
                m_guidance = CaptureGuidancePayload.CreateDefault();
            }
        }

        public void ConfigureLiveScanNetwork(string json)
        {
            if (string.IsNullOrWhiteSpace(json))
            {
                return;
            }

            try
            {
                m_networkConfig = JsonUtility.FromJson<LiveScanNetworkConfig>(json)
                    ?? new LiveScanNetworkConfig();
            }
            catch (Exception exception)
            {
                Debug.LogWarning($"[SwiftBridgeHost] Invalid live scan config JSON: {exception.Message}");
                m_networkConfig = new LiveScanNetworkConfig();
            }

            ApplyStoredLiveScanNetworkConfig();
        }

        /// <summary>
        /// Pushes the Swift-provided API URL and JWT to live-scan managers once the scene exists.
        /// Safe to call multiple times (ConfigureLiveScanNetwork runs before SkinScanScene loads).
        /// </summary>
        public void ApplyStoredLiveScanNetworkConfig()
        {
            if (string.IsNullOrWhiteSpace(m_networkConfig.apiBaseUrl))
            {
                return;
            }

            var networkManager = FindAnyObjectByType<LiveNetworkManager>();
            networkManager?.Configure(m_networkConfig.apiBaseUrl, m_networkConfig.bearerToken);

            var liveManager = FindAnyObjectByType<ARLiveScanManager>();
            liveManager?.ConfigureNetwork(
                m_networkConfig.apiBaseUrl,
                m_networkConfig.bearerToken);
        }

        /// <summary>
        /// Legacy entry point: jumps straight into static capture (no mode menu).
        /// </summary>
        public void BeginCaptureFlow(string _)
        {
            StartCoroutine(BeginCaptureFlowCoroutine());
        }

        /// <summary>
        /// Shows the AR mode menu (live scan vs static capture).
        /// </summary>
        public void BeginScanScene(string _)
        {
            StartCoroutine(BeginScanSceneCoroutine());
        }

        /// <summary>
        /// Starts static capture after the user picks AR Capturing in the mode menu.
        /// </summary>
        public void StartStaticCaptureFromModeMenu(string _)
        {
            if (m_captureEnvironmentReady)
            {
                BeginStaticCaptureImmediately();
                return;
            }

            StartCoroutine(BeginCaptureFlowCoroutine());
        }

        /// <summary>
        /// Starts live AR guidance and inference after the user picks AR Live Scan.
        /// </summary>
        public void StartLiveScanFromModeMenu(string _)
        {
            if (m_captureEnvironmentReady)
            {
                BeginLiveScanImmediately();
                return;
            }

            StartCoroutine(BeginLiveScanFlowCoroutine());
        }

        public void RequestCancel(string _)
        {
            NativeCaptureBridge.DeliverCancel();
        }

        /// <summary>
        /// Receives native iOS URLSession verify responses from the Swift host.
        /// </summary>
        public void OnNativeLiveVerifyResponse(string json)
        {
            NativeLiveVerifyBridge.HandleResponse(json);
        }

        private IEnumerator BeginScanSceneCoroutine()
        {
            yield return PrepareCaptureEnvironmentOnce();

            ARModeSelector selector = null;
            for (var attempt = 0; attempt < 30 && selector == null; attempt++)
            {
                selector = FindAnyObjectByType<ARModeSelector>();
                if (selector == null)
                {
                    yield return null;
                }
            }

            if (selector == null)
            {
                Debug.LogError("[SwiftBridgeHost] ARModeSelector was not found in the active scene.");
                NativeCaptureBridge.DeliverCancel();
                yield break;
            }

            selector.ReturnToModeSelection();
            ApplyStoredLiveScanNetworkConfig();
        }

        private IEnumerator BeginCaptureFlowCoroutine()
        {
            yield return PrepareCaptureEnvironmentOnce();
            BeginStaticCaptureImmediately();
        }

        private IEnumerator BeginLiveScanFlowCoroutine()
        {
            yield return PrepareCaptureEnvironmentOnce();
            BeginLiveScanImmediately();
        }

        private IEnumerator PrepareCaptureEnvironmentOnce()
        {
            if (m_captureEnvironmentReady)
            {
                yield break;
            }

            yield return ArCaptureEnvironmentPreparer.Prepare();
            m_captureEnvironmentReady = true;
        }

        private void BeginStaticCaptureImmediately()
        {
            m_captureController = FindAnyObjectByType<SkinCaptureController>();
            if (m_captureController == null)
            {
                Debug.LogError("[SwiftBridgeHost] SkinCaptureController was not found in the active scene.");
                NativeCaptureBridge.DeliverCancel();
                return;
            }

            m_captureController.BeginCapture(m_guidance ?? CaptureGuidancePayload.CreateDefault());
        }

        private void BeginLiveScanImmediately()
        {
            m_captureController = FindAnyObjectByType<SkinCaptureController>();
            if (m_captureController == null)
            {
                Debug.LogError("[SwiftBridgeHost] SkinCaptureController was not found in the active scene.");
                NativeCaptureBridge.DeliverCancel();
                return;
            }

            m_captureController.BeginLiveGuidance(m_guidance ?? CaptureGuidancePayload.CreateDefault());

            var liveManager = FindAnyObjectByType<ARLiveScanManager>();
            if (liveManager == null)
            {
                Debug.LogError("[SwiftBridgeHost] ARLiveScanManager was not found in the active scene.");
                m_captureController.EndGuidance();
                NativeCaptureBridge.DeliverCancel();
                return;
            }

            ApplyStoredLiveScanNetworkConfig();
            liveManager.StartLiveScan();
        }
    }
}

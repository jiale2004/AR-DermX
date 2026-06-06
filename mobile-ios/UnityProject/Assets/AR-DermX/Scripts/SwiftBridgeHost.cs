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
        private SkinCaptureController m_captureController;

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

        public void BeginCaptureFlow(string _)
        {
            StartCoroutine(BeginCaptureFlowCoroutine());
        }

        private IEnumerator BeginCaptureFlowCoroutine()
        {
            yield return ArCaptureEnvironmentPreparer.Prepare();

            m_captureController = FindAnyObjectByType<SkinCaptureController>();
            if (m_captureController == null)
            {
                Debug.LogError("[SwiftBridgeHost] SkinCaptureController was not found in the active scene.");
                NativeCaptureBridge.DeliverCancel();
                yield break;
            }

            m_captureController.BeginCapture(m_guidance ?? CaptureGuidancePayload.CreateDefault());
        }

        public void RequestCancel(string _)
        {
            NativeCaptureBridge.DeliverCancel();
        }
    }
}

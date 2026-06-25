using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Routes live-scan status updates through the shared ScanGuidanceUI overlay.
    /// </summary>
    public sealed class LiveScanUIManager : MonoBehaviour
    {
        [SerializeField] private SkinCaptureController m_guidanceController;

        private void Awake()
        {
            if (m_guidanceController == null)
            {
                m_guidanceController = FindAnyObjectByType<SkinCaptureController>();
            }
        }

        /// <summary>
        /// Legacy bind hook retained for bootstrap compatibility; live scan uses ScanGuidanceUI directly.
        /// </summary>
        public void Bind(
            GameObject liveRoot,
            Image reticleImage,
            TextMeshProUGUI statusLabel,
            Button stopAndSaveButton)
        {
        }

        public void SetLiveRootVisible(bool visible)
        {
        }

        public void SetReticleVisible(bool visible)
        {
        }

        public void SetStatusText(string message)
        {
            m_guidanceController?.SetLiveScanStatus(message);
        }

        public void ShowLatestResult(LiveScanResult result)
        {
            m_guidanceController?.ShowLatestLiveResult(result);
        }

        public void ShowNetworkError(string message)
        {
            m_guidanceController?.SetLiveScanStatus($"Scanning... (waiting: {message})");
        }

        public void SetStopButtonInteractable(bool interactable)
        {
            var captureButton = ScanSceneUiLookup.FindComponent<Button>("Capture");
            if (captureButton != null)
            {
                captureButton.interactable = interactable;
            }
        }

        public void ShowSaveStatus(string message, bool succeeded)
        {
            m_guidanceController?.SetLiveScanStatus(message ?? string.Empty);
            SetStopButtonInteractable(succeeded);
        }
    }
}

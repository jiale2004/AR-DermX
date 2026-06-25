using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Live AR overlay: reticle, rolling diagnosis text, and stop/save control.
    /// </summary>
    public sealed class LiveScanUIManager : MonoBehaviour
    {
        [SerializeField] private GameObject m_liveRoot;
        [SerializeField] private Image m_reticleImage;
        [SerializeField] private TextMeshProUGUI m_statusLabel;
        [SerializeField] private Button m_stopAndSaveButton;

        public event Action StopAndSaveRequested;

        /// <summary>
        /// Injects runtime-built UI references. Must be called before the component
        /// is enabled so <see cref="Awake"/> can wire the button and hide the overlay.
        /// </summary>
        public void Bind(
            GameObject liveRoot,
            Image reticleImage,
            TextMeshProUGUI statusLabel,
            Button stopAndSaveButton)
        {
            m_liveRoot = liveRoot;
            m_reticleImage = reticleImage;
            m_statusLabel = statusLabel;
            m_stopAndSaveButton = stopAndSaveButton;
        }

        private void Awake()
        {
            if (m_stopAndSaveButton != null)
            {
                m_stopAndSaveButton.onClick.AddListener(OnStopAndSavePressed);
            }

            SetLiveRootVisible(false);
            SetStatusText("Scanning...");
        }

        public void SetLiveRootVisible(bool visible)
        {
            if (m_liveRoot != null)
            {
                m_liveRoot.SetActive(visible);
            }
            else
            {
                gameObject.SetActive(visible);
            }
        }

        public void SetReticleVisible(bool visible)
        {
            if (m_reticleImage != null)
            {
                m_reticleImage.enabled = visible;
            }
        }

        public void SetStatusText(string message)
        {
            if (m_statusLabel != null)
            {
                m_statusLabel.text = message ?? string.Empty;
            }
        }

        public void ShowLatestResult(LiveScanResult result)
        {
            if (result == null)
            {
                SetStatusText("Scanning...");
                return;
            }

            SetStatusText($"Scanning... -> {result.PredictedClass}: {result.ConfidencePercent:F0}%");
        }

        public void ShowNetworkError(string message)
        {
            SetStatusText($"Scanning... (waiting: {message})");
        }

        public void SetStopButtonInteractable(bool interactable)
        {
            if (m_stopAndSaveButton != null)
            {
                m_stopAndSaveButton.interactable = interactable;
            }
        }

        public void ShowSaveStatus(string message, bool succeeded)
        {
            SetStatusText(message ?? string.Empty);
            if (m_stopAndSaveButton != null)
            {
                m_stopAndSaveButton.interactable = succeeded;
            }
        }

        private void OnStopAndSavePressed()
        {
            StopAndSaveRequested?.Invoke();
        }

        private void OnDestroy()
        {
            if (m_stopAndSaveButton != null)
            {
                m_stopAndSaveButton.onClick.RemoveListener(OnStopAndSavePressed);
            }
        }
    }
}

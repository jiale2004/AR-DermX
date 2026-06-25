using System.Collections;
using UnityEngine;
using UnityEngine.XR.ARFoundation;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Polls the AR camera every two seconds, posts 224×224 JPEG frames to the backend,
    /// and updates the live overlay with raw model predictions (no anatomical priors).
    /// </summary>
    public sealed class ARLiveScanManager : MonoBehaviour
    {
        private const float FramePollIntervalSeconds = 2.0f;

        [SerializeField] private ARCameraManager m_cameraManager;
        [SerializeField] private LiveNetworkManager m_networkManager;
        [SerializeField] private LiveScanUIManager m_uiManager;

        private Coroutine m_pollCoroutine;
        private bool m_isRunning;
        private bool m_requestInFlight;
        private bool m_isSaving;

        public bool IsRunning => m_isRunning;

        private void Awake()
        {
            if (m_cameraManager == null)
            {
                m_cameraManager = FindAnyObjectByType<ARCameraManager>();
            }

            if (m_networkManager == null)
            {
                m_networkManager = FindAnyObjectByType<LiveNetworkManager>();
            }

            if (m_uiManager == null)
            {
                m_uiManager = FindAnyObjectByType<LiveScanUIManager>();
            }

            if (m_uiManager != null)
            {
                m_uiManager.StopAndSaveRequested += HandleStopAndSaveRequested;
            }

            if (m_networkManager != null)
            {
                m_networkManager.ResultReceived += HandleResultReceived;
                m_networkManager.RequestFailed += HandleRequestFailed;
                m_networkManager.SessionSaved += HandleSessionSaved;
                m_networkManager.SessionSaveFailed += HandleSessionSaveFailed;
            }
        }

        public void ConfigureNetwork(string apiBaseUrl, string bearerToken)
        {
            m_networkManager?.Configure(apiBaseUrl, bearerToken);
        }

        public void StartLiveScan()
        {
            if (m_isRunning)
            {
                return;
            }

            if (m_cameraManager == null || m_networkManager == null || m_uiManager == null)
            {
                Debug.LogError("[ARLiveScanManager] Missing camera, network, or UI references.");
                return;
            }

            m_networkManager.ClearSession();
            m_uiManager.SetLiveRootVisible(true);
            m_uiManager.SetReticleVisible(true);
            m_uiManager.SetStatusText("Scanning...");
            m_uiManager.SetStopButtonInteractable(true);

            m_isRunning = true;
            m_pollCoroutine = StartCoroutine(FramePollLoopCoroutine());
        }

        public void StopLiveScanWithoutSave()
        {
            StopPolling();
            m_uiManager?.SetLiveRootVisible(false);
        }

        private void HandleStopAndSaveRequested()
        {
            if (m_isSaving)
            {
                return;
            }

            StartCoroutine(StopSaveAndResetCoroutine());
        }

        private IEnumerator StopSaveAndResetCoroutine()
        {
            m_isSaving = true;
            StopPolling();
            m_uiManager?.SetStopButtonInteractable(false);
            m_uiManager?.SetStatusText("Saving best result...");

            if (m_networkManager != null)
            {
                yield return m_networkManager.SaveBestSessionResultCoroutine(OnSaveFinished);
            }

            yield return new WaitForSeconds(1.2f);

            m_networkManager?.ClearSession();
            m_uiManager?.SetLiveRootVisible(false);
            m_isSaving = false;

            ARModeSelector.Instance?.ReturnToModeSelection();
        }

        private void OnSaveFinished()
        {
            // Completion events are surfaced by LiveNetworkManager.
        }

        private IEnumerator FramePollLoopCoroutine()
        {
            while (m_isRunning)
            {
                yield return new WaitForSeconds(FramePollIntervalSeconds);

                if (!m_isRunning || m_requestInFlight)
                {
                    continue;
                }

                if (!LiveCpuImageEncoder.TryEncodeLatestFrame(m_cameraManager, out var jpegBytes))
                {
                    m_uiManager?.ShowNetworkError("camera frame unavailable");
                    continue;
                }

                m_requestInFlight = true;
                yield return m_networkManager.PostVerifyFrameCoroutine(jpegBytes, null, null);
                m_requestInFlight = false;
            }
        }

        private void StopPolling()
        {
            m_isRunning = false;
            m_requestInFlight = false;

            if (m_pollCoroutine != null)
            {
                StopCoroutine(m_pollCoroutine);
                m_pollCoroutine = null;
            }
        }

        private void HandleResultReceived(LiveScanResult result)
        {
            m_uiManager?.ShowLatestResult(result);
        }

        private void HandleRequestFailed(string message)
        {
            m_uiManager?.ShowNetworkError(message);
        }

        private void HandleSessionSaved(string message)
        {
            m_uiManager?.ShowSaveStatus(message, succeeded: true);
        }

        private void HandleSessionSaveFailed(string message)
        {
            m_uiManager?.ShowSaveStatus($"Save failed: {message}", succeeded: false);
        }

        private void OnDestroy()
        {
            StopPolling();

            if (m_uiManager != null)
            {
                m_uiManager.StopAndSaveRequested -= HandleStopAndSaveRequested;
            }

            if (m_networkManager != null)
            {
                m_networkManager.ResultReceived -= HandleResultReceived;
                m_networkManager.RequestFailed -= HandleRequestFailed;
                m_networkManager.SessionSaved -= HandleSessionSaved;
                m_networkManager.SessionSaveFailed -= HandleSessionSaveFailed;
            }
        }
    }
}

using System;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Entry menu for SkinScanScene: choose static photo capture or continuous live AR inference.
    /// </summary>
    public sealed class ARModeSelector : MonoBehaviour
    {
        public static ARModeSelector Instance { get; private set; }

        [SerializeField] private GameObject m_modeSelectionRoot;
        [SerializeField] private GameObject m_staticCaptureRoot;
        [SerializeField] private Button m_liveScanButton;
        [SerializeField] private Button m_staticCaptureButton;
        [SerializeField] private ARLiveScanManager m_liveScanManager;
        [SerializeField] private LiveScanUIManager m_liveScanUiManager;
        [SerializeField] private SkinCaptureController m_skinCaptureController;

        public event Action LiveScanSelected;
        public event Action StaticCaptureSelected;

        /// <summary>
        /// Injects runtime-built UI references. Must be called before the component
        /// is enabled so <see cref="Awake"/> can wire the buttons and show the menu.
        /// </summary>
        public void Bind(
            GameObject modeSelectionRoot,
            GameObject staticCaptureRoot,
            Button liveScanButton,
            Button staticCaptureButton)
        {
            m_modeSelectionRoot = modeSelectionRoot;
            m_staticCaptureRoot = staticCaptureRoot;
            m_liveScanButton = liveScanButton;
            m_staticCaptureButton = staticCaptureButton;
        }

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Debug.LogWarning("[ARModeSelector] Duplicate instance detected; replacing.");
            }

            Instance = this;

            if (m_liveScanManager == null)
            {
                m_liveScanManager = FindAnyObjectByType<ARLiveScanManager>();
            }

            if (m_liveScanUiManager == null)
            {
                m_liveScanUiManager = FindAnyObjectByType<LiveScanUIManager>();
            }

            if (m_skinCaptureController == null)
            {
                m_skinCaptureController = FindAnyObjectByType<SkinCaptureController>();
            }

            if (m_staticCaptureRoot == null)
            {
                m_staticCaptureRoot = ScanSceneUiLookup.Find("ScanGuidanceUI");
            }

            WireButtons();
            ReturnToModeSelection();
        }

        public void ReturnToModeSelection()
        {
            m_liveScanManager?.StopLiveScanWithoutSave();
            m_liveScanUiManager?.SetLiveRootVisible(false);
            m_skinCaptureController?.EndGuidance();
            LiveModeOverlayGate.Instance?.SetMode(LiveModeOverlayGate.OverlayMode.ModeMenu);

            SetRootActive(m_modeSelectionRoot, true);
            SetRootActive(m_staticCaptureRoot, false);
        }

        public void SelectLiveScanMode()
        {
            LiveModeOverlayGate.Instance?.SetMode(LiveModeOverlayGate.OverlayMode.StaticCapture);

            SetRootActive(m_modeSelectionRoot, false);
            SetRootActive(m_staticCaptureRoot, true);
            m_liveScanUiManager?.SetLiveRootVisible(false);

            LiveScanSelected?.Invoke();

            var host = SwiftBridgeHost.Instance;
            if (host != null)
            {
                host.StartLiveScanFromModeMenu(string.Empty);
                return;
            }

            m_skinCaptureController?.BeginLiveGuidance(CaptureGuidancePayload.CreateDefault());
            m_liveScanManager?.StartLiveScan();
        }

        public void SelectStaticCaptureMode()
        {
            LiveModeOverlayGate.Instance?.SetMode(LiveModeOverlayGate.OverlayMode.StaticCapture);

            SetRootActive(m_modeSelectionRoot, false);
            SetRootActive(m_staticCaptureRoot, true);
            m_liveScanUiManager?.SetLiveRootVisible(false);

            StaticCaptureSelected?.Invoke();

            var host = SwiftBridgeHost.Instance;
            if (host != null)
            {
                host.StartStaticCaptureFromModeMenu(string.Empty);
                return;
            }

            m_skinCaptureController?.BeginCapture(CaptureGuidancePayload.CreateDefault());
        }

        public void CancelFromModeMenu()
        {
            m_liveScanManager?.StopLiveScanWithoutSave();
            NativeCaptureBridge.DeliverCancel();
        }

        private void WireButtons()
        {
            if (m_liveScanButton != null)
            {
                m_liveScanButton.onClick.AddListener(SelectLiveScanMode);
            }

            if (m_staticCaptureButton != null)
            {
                m_staticCaptureButton.onClick.AddListener(SelectStaticCaptureMode);
            }

            var cancelButton = GameObject.Find("CancelModeButton")?.GetComponent<Button>();
            if (cancelButton != null)
            {
                cancelButton.onClick.AddListener(CancelFromModeMenu);
            }
        }

        private static void SetRootActive(GameObject root, bool active)
        {
            if (root != null)
            {
                root.SetActive(active);
            }
        }

        private void OnDestroy()
        {
            if (Instance == this)
            {
                Instance = null;
            }

            if (m_liveScanButton != null)
            {
                m_liveScanButton.onClick.RemoveListener(SelectLiveScanMode);
            }

            if (m_staticCaptureButton != null)
            {
                m_staticCaptureButton.onClick.RemoveListener(SelectStaticCaptureMode);
            }

            var cancelButton = GameObject.Find("CancelModeButton")?.GetComponent<Button>();
            if (cancelButton != null)
            {
                cancelButton.onClick.RemoveListener(CancelFromModeMenu);
            }
        }
    }
}

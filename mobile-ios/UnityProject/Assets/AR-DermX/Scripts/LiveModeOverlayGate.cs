using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Controls whether the runtime LiveModeCanvas overlay participates in UI input.
    /// The overlay must be disabled during static AR Capturing so ScanGuidanceUI
    /// buttons receive pointer events.
    /// </summary>
    public sealed class LiveModeOverlayGate : MonoBehaviour
    {
        public enum OverlayMode
        {
            ModeMenu,
            LiveScan,
            StaticCapture
        }

        public static LiveModeOverlayGate Instance { get; private set; }

        private Canvas m_canvas;
        private GraphicRaycaster m_raycaster;

        public static LiveModeOverlayGate EnsureOn(Canvas overlayCanvas)
        {
            if (overlayCanvas == null)
            {
                return null;
            }

            var gate = overlayCanvas.GetComponent<LiveModeOverlayGate>();
            if (gate == null)
            {
                gate = overlayCanvas.gameObject.AddComponent<LiveModeOverlayGate>();
            }

            gate.Initialize(overlayCanvas);
            return gate;
        }

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Debug.LogWarning("[LiveModeOverlayGate] Duplicate instance detected; replacing.");
            }

            Instance = this;

            if (m_canvas == null)
            {
                Initialize(GetComponent<Canvas>());
            }
        }

        public void Initialize(Canvas overlayCanvas)
        {
            m_canvas = overlayCanvas;
            m_raycaster = overlayCanvas != null
                ? overlayCanvas.GetComponent<GraphicRaycaster>()
                : null;
        }

        public void SetMode(OverlayMode mode)
        {
            var overlayInputEnabled = mode == OverlayMode.ModeMenu;

            if (m_canvas != null)
            {
                m_canvas.enabled = overlayInputEnabled;
            }

            if (m_raycaster != null)
            {
                m_raycaster.enabled = overlayInputEnabled;
            }

            if (mode == OverlayMode.StaticCapture || mode == OverlayMode.LiveScan)
            {
                RaiseStaticCaptureCanvas();
            }
        }

        private static void RaiseStaticCaptureCanvas()
        {
            var staticRoot = ScanSceneUiLookup.Find("ScanGuidanceUI");
            if (staticRoot == null)
            {
                return;
            }

            var staticCanvas = staticRoot.GetComponent<Canvas>();
            if (staticCanvas == null)
            {
                return;
            }

            staticCanvas.overrideSorting = true;
            staticCanvas.sortingOrder = 110;
        }

        private void OnDestroy()
        {
            if (Instance == this)
            {
                Instance = null;
            }
        }
    }
}

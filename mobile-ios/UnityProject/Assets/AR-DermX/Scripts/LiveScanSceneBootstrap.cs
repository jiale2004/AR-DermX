using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Programmatically builds the Live AR Scan mode menu and overlay in SkinScanScene,
    /// then wires the managers. Follows the same runtime-construction convention as
    /// <see cref="ScanSceneBootstrap"/> so the scene YAML needs no manual editing.
    /// </summary>
    public static class LiveScanSceneBootstrap
    {
        private const string SceneName = "SkinScanScene";
        private const string OverlayCanvasName = "LiveModeCanvas";
        private const string ModeSelectionRootName = "ModeSelectionUI";
        private const string LiveScanRootName = "LiveScanUI";
        private const string SystemsRootName = "LiveScanSystems";

        private static readonly Color s_panelColor = new Color(0.04f, 0.05f, 0.08f, 0.86f);
        private static readonly Color s_primaryButtonColor = new Color(0.67f, 0.53f, 0.43f, 0.96f);
        private static readonly Color s_secondaryButtonColor = new Color(0.16f, 0.18f, 0.22f, 0.95f);
        private static readonly Color s_stopButtonColor = new Color(0.78f, 0.27f, 0.27f, 0.96f);
        private static readonly Vector2 s_referenceResolution = new Vector2(1080f, 1920f);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (SceneManager.GetActiveScene().name != SceneName)
            {
                return;
            }

            if (Object.FindAnyObjectByType<ARModeSelector>() != null)
            {
                return;
            }

            ScanSceneBootstrap.EnsureCaptureControllerExists();

            EnsureEventSystem();

            var canvas = CreateOverlayCanvas();
            LiveModeOverlayGate.EnsureOn(canvas);

            var modeSelectionRoot = BuildModeSelectionUi(canvas.transform, out var liveButton, out var staticButton);
            var liveScanRoot = BuildLiveScanUi(
                canvas.transform,
                out var reticleImage,
                out var statusLabel,
                out var stopButton);

            var staticCaptureRoot = ScanSceneUiLookup.Find("ScanGuidanceUI");

            // Build the systems object inactive so component Awake() runs only after
            // all components are attached and UI references have been bound.
            var systemsObject = new GameObject(SystemsRootName);
            systemsObject.SetActive(false);

            var networkManager = systemsObject.AddComponent<LiveNetworkManager>();
            var uiManager = systemsObject.AddComponent<LiveScanUIManager>();
            systemsObject.AddComponent<ARLiveScanManager>();
            var modeSelector = systemsObject.AddComponent<ARModeSelector>();

            uiManager.Bind(liveScanRoot, reticleImage, statusLabel, stopButton);
            modeSelector.Bind(modeSelectionRoot, staticCaptureRoot, liveButton, staticButton);

            // Keep the static guidance UI reference resolvable even if it loads later.
            if (networkManager != null)
            {
                networkManager.Configure(ResolveApiBaseUrl(), string.Empty);
            }

            systemsObject.SetActive(true);
        }

        private static string ResolveApiBaseUrl()
        {
            // Allow a Swift host or build pipeline to override via environment.
            var fromEnv = System.Environment.GetEnvironmentVariable("ARDERMX_API_BASE_URL");
            return string.IsNullOrWhiteSpace(fromEnv) ? "http://localhost:8000/api/v1" : fromEnv;
        }

        private static void EnsureEventSystem()
        {
            if (Object.FindAnyObjectByType<EventSystem>() != null)
            {
                return;
            }

            var eventSystem = new GameObject("EventSystem", typeof(EventSystem));
            eventSystem.AddComponent<StandaloneInputModule>();
        }

        private static Canvas CreateOverlayCanvas()
        {
            var canvasObject = new GameObject(
                OverlayCanvasName,
                typeof(Canvas),
                typeof(CanvasScaler),
                typeof(GraphicRaycaster));

            var canvas = canvasObject.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 100;

            var scaler = canvasObject.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = s_referenceResolution;
            scaler.matchWidthOrHeight = 0.5f;

            return canvas;
        }

        private static GameObject BuildModeSelectionUi(
            Transform parent,
            out Button liveScanButton,
            out Button staticCaptureButton)
        {
            var root = CreateUiObject(ModeSelectionRootName, parent);
            StretchFull(root.GetComponent<RectTransform>());

            var background = root.AddComponent<Image>();
            background.color = s_panelColor;

            CreateLabel(
                root.transform,
                "TitleText",
                "Choose Scan Mode",
                new Vector2(0f, 360f),
                new Vector2(900f, 120f),
                54f,
                FontStyles.Bold);

            CreateLabel(
                root.transform,
                "SubtitleText",
                "AR Live Scan analyzes continuously using the model only.\nAR Capturing takes a single guided photo.",
                new Vector2(0f, 230f),
                new Vector2(900f, 140f),
                30f,
                FontStyles.Normal);

            liveScanButton = CreateButton(
                root.transform,
                "LiveScanButton",
                "AR Live Scan",
                new Vector2(0f, 40f),
                new Vector2(620f, 150f),
                s_primaryButtonColor);

            staticCaptureButton = CreateButton(
                root.transform,
                "StaticCaptureButton",
                "AR Capturing",
                new Vector2(0f, -150f),
                new Vector2(620f, 150f),
                s_secondaryButtonColor);

            CreateButton(
                root.transform,
                "CancelModeButton",
                "Cancel",
                new Vector2(0f, -320f),
                new Vector2(420f, 110f),
                s_secondaryButtonColor);

            return root;
        }

        private static GameObject BuildLiveScanUi(
            Transform parent,
            out Image reticleImage,
            out TextMeshProUGUI statusLabel,
            out Button stopAndSaveButton)
        {
            var root = CreateUiObject(LiveScanRootName, parent);
            StretchFull(root.GetComponent<RectTransform>());

            var reticleObject = CreateUiObject("ReticleImage", root.transform);
            var reticleRect = reticleObject.GetComponent<RectTransform>();
            reticleRect.anchorMin = new Vector2(0.5f, 0.5f);
            reticleRect.anchorMax = new Vector2(0.5f, 0.5f);
            reticleRect.pivot = new Vector2(0.5f, 0.5f);
            reticleRect.sizeDelta = new Vector2(520f, 520f);
            reticleRect.anchoredPosition = Vector2.zero;

            reticleImage = reticleObject.AddComponent<Image>();
            reticleImage.sprite = ScanUiSpriteFactory.GetReticleSprite();
            reticleImage.color = new Color(1f, 1f, 1f, 0.85f);
            reticleImage.raycastTarget = false;
            reticleImage.preserveAspect = true;

            statusLabel = CreateLabel(
                root.transform,
                "StatusLabel",
                "Scanning...",
                new Vector2(0f, 420f),
                new Vector2(960f, 96f),
                40f,
                FontStyles.Bold);
            var statusBackground = statusLabel.gameObject.AddComponent<Outline>();
            statusBackground.effectColor = new Color(0f, 0f, 0f, 0.8f);
            statusBackground.effectDistance = new Vector2(2f, -2f);

            stopAndSaveButton = CreateButton(
                root.transform,
                "StopAndSaveButton",
                "Stop Scan & Save",
                new Vector2(0f, 0f),
                new Vector2(640f, 150f),
                s_stopButtonColor);
            var stopRect = stopAndSaveButton.GetComponent<RectTransform>();
            stopRect.anchorMin = new Vector2(0.5f, 0f);
            stopRect.anchorMax = new Vector2(0.5f, 0f);
            stopRect.pivot = new Vector2(0.5f, 0f);
            stopRect.anchoredPosition = new Vector2(0f, 180f);

            return root;
        }

        private static GameObject CreateUiObject(string name, Transform parent)
        {
            var uiObject = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer));
            uiObject.layer = LayerMask.NameToLayer("UI");
            uiObject.transform.SetParent(parent, false);
            return uiObject;
        }

        private static void StretchFull(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }

        private static Button CreateButton(
            Transform parent,
            string name,
            string label,
            Vector2 anchoredPosition,
            Vector2 size,
            Color color)
        {
            var buttonObject = CreateUiObject(name, parent);
            var rect = buttonObject.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0.5f, 0.5f);
            rect.anchorMax = new Vector2(0.5f, 0.5f);
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.sizeDelta = size;
            rect.anchoredPosition = anchoredPosition;

            var image = buttonObject.AddComponent<Image>();
            image.sprite = ScanUiSpriteFactory.GetCircleSprite();
            image.type = Image.Type.Simple;
            image.color = color;

            var button = buttonObject.AddComponent<Button>();
            button.targetGraphic = image;

            CreateLabel(
                buttonObject.transform,
                $"{name}Label",
                label,
                Vector2.zero,
                size,
                36f,
                FontStyles.Bold);

            return button;
        }

        private static TextMeshProUGUI CreateLabel(
            Transform parent,
            string name,
            string text,
            Vector2 anchoredPosition,
            Vector2 size,
            float fontSize,
            FontStyles fontStyle)
        {
            var labelObject = CreateUiObject(name, parent);
            var rect = labelObject.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0.5f, 0.5f);
            rect.anchorMax = new Vector2(0.5f, 0.5f);
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.sizeDelta = size;
            rect.anchoredPosition = anchoredPosition;

            var label = labelObject.AddComponent<TextMeshProUGUI>();
            label.text = text;
            label.fontSize = fontSize;
            label.fontStyle = fontStyle;
            label.color = Color.white;
            label.alignment = TextAlignmentOptions.Center;
            label.enableWordWrapping = true;
            label.raycastTarget = false;

            return label;
        }
    }
}

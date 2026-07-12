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
        private const string SystemsRootName = "LiveScanSystems";

        // Figma M08 (393×852) scaled to Unity reference resolution 1080×1920.
        private const float FigmaWidthScale = 1080f / 393f;
        private const float FigmaHeightScale = 1920f / 852f;

        private static readonly Color s_modeOverlayColor = new Color(10f / 255f, 13f / 255f, 20f / 255f, 0.86f);
        private static readonly Color s_primaryButtonColor = new Color(171f / 255f, 136f / 255f, 110f / 255f, 1f);
        private static readonly Color s_secondaryButtonColor = new Color(41f / 255f, 46f / 255f, 56f / 255f, 1f);
        private static readonly Color s_subtitleTextColor = new Color(176f / 255f, 184f / 255f, 196f / 255f, 1f);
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

            var staticCaptureRoot = ScanSceneUiLookup.Find("ScanGuidanceUI");

            // Build the systems object inactive so component Awake() runs only after
            // all components are attached and UI references have been bound.
            var systemsObject = new GameObject(SystemsRootName);
            systemsObject.SetActive(false);

            var networkManager = systemsObject.AddComponent<LiveNetworkManager>();
            var uiManager = systemsObject.AddComponent<LiveScanUIManager>();
            systemsObject.AddComponent<ARLiveScanManager>();
            var modeSelector = systemsObject.AddComponent<ARModeSelector>();

            modeSelector.Bind(modeSelectionRoot, staticCaptureRoot, liveButton, staticButton);

            systemsObject.SetActive(true);

            var bridgeHost = SwiftBridgeHost.Instance;
            if (bridgeHost != null)
            {
                bridgeHost.ApplyStoredLiveScanNetworkConfig();
            }
            else if (networkManager != null)
            {
                networkManager.Configure(ResolveApiBaseUrl(), string.Empty);
            }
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
            background.color = s_modeOverlayColor;
            background.raycastTarget = true;

            var contentStack = CreateUiObject("ModeMenuContent", root.transform);
            var contentRect = contentStack.GetComponent<RectTransform>();
            contentRect.anchorMin = new Vector2(0.5f, 0.5f);
            contentRect.anchorMax = new Vector2(0.5f, 0.5f);
            contentRect.pivot = new Vector2(0.5f, 0.5f);
            contentRect.anchoredPosition = new Vector2(0f, ScaleY(-28f));
            contentRect.sizeDelta = new Vector2(ScaleX(353f), 0f);

            var layout = contentStack.AddComponent<VerticalLayoutGroup>();
            layout.childAlignment = TextAnchor.MiddleCenter;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;
            layout.spacing = 0f;

            CreateStackedLabel(
                contentStack.transform,
                "TitleText",
                "Choose Scan Mode",
                ScaleX(353f),
                ScaleFont(28f),
                FontStyles.Bold,
                Color.white);

            CreateStackSpacer(contentStack.transform, 16f);

            CreateStackedLabel(
                contentStack.transform,
                "SubtitleText",
                "AR Live Scan analyzes continuously using the model only.\nAR Capturing takes a single guided photo.",
                ScaleX(329f),
                ScaleFont(14f),
                FontStyles.Normal,
                s_subtitleTextColor);

            CreateStackSpacer(contentStack.transform, 49f);

            liveScanButton = CreateStackedPillButton(
                contentStack.transform,
                "LiveScanButton",
                "AR Live Scan",
                ScaleX(321f),
                ScaleY(56f),
                s_primaryButtonColor);

            CreateStackSpacer(contentStack.transform, 14f);

            staticCaptureButton = CreateStackedPillButton(
                contentStack.transform,
                "StaticCaptureButton",
                "AR Capturing",
                ScaleX(321f),
                ScaleY(56f),
                s_secondaryButtonColor);

            CreateStackSpacer(contentStack.transform, 24f);

            CreateStackedPillButton(
                contentStack.transform,
                "CancelModeButton",
                "Cancel",
                ScaleX(120f),
                ScaleY(48f),
                s_secondaryButtonColor);

            var fitter = contentStack.AddComponent<ContentSizeFitter>();
            fitter.horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            fitter.verticalFit = ContentSizeFitter.FitMode.PreferredSize;

            return root;
        }

        private static float ScaleX(float figmaPixels)
        {
            return figmaPixels * FigmaWidthScale;
        }

        private static float ScaleY(float figmaPixels)
        {
            return figmaPixels * FigmaHeightScale;
        }

        private static float ScaleFont(float figmaFontSize)
        {
            return figmaFontSize * FigmaWidthScale;
        }

        private static void CreateStackSpacer(Transform parent, float figmaHeight)
        {
            var spacer = CreateUiObject("Spacer", parent);
            var layoutElement = spacer.AddComponent<LayoutElement>();
            layoutElement.preferredHeight = ScaleY(figmaHeight);
            layoutElement.minHeight = layoutElement.preferredHeight;
        }

        private static void CreateStackedLabel(
            Transform parent,
            string name,
            string text,
            float preferredWidth,
            float fontSize,
            FontStyles fontStyle,
            Color color)
        {
            var labelObject = CreateUiObject(name, parent);
            var layoutElement = labelObject.AddComponent<LayoutElement>();
            layoutElement.preferredWidth = preferredWidth;
            layoutElement.minWidth = preferredWidth;

            var label = labelObject.AddComponent<TextMeshProUGUI>();
            label.text = text;
            label.fontSize = fontSize;
            label.fontStyle = fontStyle;
            label.color = color;
            label.alignment = TextAlignmentOptions.Center;
            label.enableWordWrapping = true;
            label.raycastTarget = false;

            var fitter = labelObject.AddComponent<ContentSizeFitter>();
            fitter.horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            fitter.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
        }

        private static Button CreateStackedPillButton(
            Transform parent,
            string name,
            string label,
            float preferredWidth,
            float preferredHeight,
            Color color)
        {
            var buttonObject = CreateUiObject(name, parent);
            var layoutElement = buttonObject.AddComponent<LayoutElement>();
            layoutElement.preferredWidth = preferredWidth;
            layoutElement.preferredHeight = preferredHeight;
            layoutElement.minWidth = preferredWidth;
            layoutElement.minHeight = preferredHeight;

            var image = buttonObject.AddComponent<Image>();
            image.sprite = ScanUiSpriteFactory.GetPillSprite();
            image.type = Image.Type.Sliced;
            image.color = color;

            var button = buttonObject.AddComponent<Button>();
            button.targetGraphic = image;

            var labelObject = CreateUiObject($"{name}Label", buttonObject.transform);
            StretchFull(labelObject.GetComponent<RectTransform>());

            var labelText = labelObject.AddComponent<TextMeshProUGUI>();
            labelText.text = label;
            labelText.fontSize = ScaleFont(14f);
            labelText.fontStyle = FontStyles.Bold;
            labelText.color = Color.white;
            labelText.alignment = TextAlignmentOptions.Center;
            labelText.verticalAlignment = VerticalAlignmentOptions.Middle;
            labelText.raycastTarget = false;

            return button;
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
    }
}

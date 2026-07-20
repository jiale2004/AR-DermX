using TMPro;
using UnityEngine;
using UnityEngine.UI;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Applies safe-area layout and circular icon styling to the scan overlay UI.
    /// </summary>
    [ExecuteAlways]
    public sealed class ScanCaptureUiStyler : MonoBehaviour
    {
        private const float TopSafeAreaPadding = 12f;
        private const float GuidanceGapBelowFrame = 20f;
        private const float LiveDistanceGuidanceBottomOffset = 248f;
        private const float LiveScanStatusGapAboveDistance = 16f;
        public static float LiveScanStatusBottomOffset =>
            LiveDistanceGuidanceBottomOffset +
            150f +
            LiveScanStatusGapAboveDistance +
            ResolveBottomSafeAreaInset();
        private const float GuidanceHorizontalPadding = 48f;
        private const string LightingPanelName = "LightingPanel";
        private const string DistancePanelName = "GuidancePanel";
        private const string DisclaimerPanelName = "DisclaimerPanel";
        private const string DisclaimerText =
            "Screening aid only — not a diagnosis. Consult a clinician for medical decisions.";
        private const float DisclaimerBottomOffset = 52f;
        private const float DisclaimerHeight = 88f;
        private static readonly Vector2 s_topGuidanceSize = new Vector2(920f, 88f);
        private static readonly Vector2 s_distanceGuidanceSize = new Vector2(920f, 150f);
        private static readonly Vector2 s_distanceLabelPosition = new Vector2(-89f, 51f);
        private const float s_distanceSliderY = -39f;
        private static readonly Vector2 s_secondaryButtonSize = new Vector2(130f, 130f);
        private static readonly Vector2 s_captureButtonSize = new Vector2(150f, 150f);
        private const float BottomRowY = 170f;
        private const float StaticSecondaryButtonSpacing = 160f;
        private static readonly Vector2 s_staticTorchPosition = new Vector2(-160f, BottomRowY);
        private static readonly Vector2 s_staticGalleryPosition = new Vector2(
            -160f - StaticSecondaryButtonSpacing,
            BottomRowY);
        private static readonly Vector2 s_staticCancelPosition = new Vector2(160f, BottomRowY);
        // Figma M09 live scan: torch/cancel sit farther from the wide Stop & Save pill.
        private static readonly Vector2 s_liveTorchPosition = new Vector2(-265f, BottomRowY);
        private static readonly Vector2 s_liveCancelPosition = new Vector2(265f, BottomRowY);
        private static readonly Vector2 s_liveStopSaveSize = new Vector2(240f, 88f);

        [SerializeField] private Color m_captureButtonColor = new Color(0.67f, 0.53f, 0.43f, 0.96f);
        [SerializeField] private Color m_secondaryButtonColor = new Color(0.12f, 0.12f, 0.12f, 0.82f);

        private static ScanGuidanceUiMode s_presentationMode = ScanGuidanceUiMode.Inactive;

        public static ScanGuidanceUiMode PresentationMode => s_presentationMode;

        public static void SetPresentationMode(ScanGuidanceUiMode mode)
        {
            s_presentationMode = mode;
        }

#if UNITY_EDITOR
        private static double s_lastEditorApplyTime;
#endif

        private void OnEnable()
        {
#if UNITY_EDITOR
            if (!Application.isPlaying)
            {
                var now = EditorApplication.timeSinceStartup;
                if (now - s_lastEditorApplyTime < 0.5d)
                {
                    return;
                }

                s_lastEditorApplyTime = now;
            }
#endif
            Apply();
        }

        public void Apply()
        {
            var canvasRoot = transform.GetComponent<RectTransform>();
            if (canvasRoot == null)
            {
                canvasRoot = GameObject.Find("ScanGuidanceUI")?.GetComponent<RectTransform>();
            }
            if (canvasRoot != null && s_presentationMode != ScanGuidanceUiMode.LiveScan)
            {
                ScanTargetingFrame.EnsureExists(canvasRoot);
            }

            ApplyLightingGuidanceAtTop();
            ApplyDistanceGuidanceBelowFrame();
            ApplyDisclaimerPresentation();
            ConfigureDistanceIndicator();
            ApplyBottomButtonRow();

            var captureController = Object.FindAnyObjectByType<SkinCaptureController>();
            captureController?.NotifyPresentationApplied();
        }

        private void ApplyBottomButtonRow()
        {
            var includeGallery = s_presentationMode == ScanGuidanceUiMode.StaticCapture;
            var isLiveScan = s_presentationMode == ScanGuidanceUiMode.LiveScan;
            var torchPosition = AddBottomInset(isLiveScan ? s_liveTorchPosition : s_staticTorchPosition);

            if (includeGallery)
            {
                SetGalleryButtonVisible(true);
                EnsureGalleryButton();
                ApplyBottomAnchoredLayout(
                    "GalleryButton",
                    ResolveGalleryPosition(torchPosition),
                    s_secondaryButtonSize);
                StyleCircleButton(
                    "GalleryButton",
                    ScanUiSpriteFactory.GetGalleryIconSprite(),
                    m_secondaryButtonColor,
                    s_secondaryButtonSize,
                    hideLabel: true);
            }
            else
            {
                SetGalleryButtonVisible(false);
            }

            ApplyBottomAnchoredLayout(
                "TorchButton",
                torchPosition,
                s_secondaryButtonSize);
            ApplyBottomAnchoredLayout(
                "Cancel",
                AddBottomInset(isLiveScan ? s_liveCancelPosition : s_staticCancelPosition),
                s_secondaryButtonSize);

            if (isLiveScan)
            {
                ApplyBottomAnchoredLayout(
                    "Capture",
                    new Vector2(0f, torchPosition.y),
                    s_liveStopSaveSize);
            }
            else
            {
                ApplyBottomAnchoredLayout(
                    "Capture",
                    new Vector2(0f, torchPosition.y),
                    s_captureButtonSize);
            }

            StyleCircleButton("TorchButton", ScanUiSpriteFactory.GetTorchIconSprite(), m_secondaryButtonColor, s_secondaryButtonSize, hideLabel: true);
            if (isLiveScan)
            {
                StyleStopSaveButton("Capture", m_captureButtonColor);
            }
            else
            {
                StyleCircleButton("Capture", ScanUiSpriteFactory.GetCaptureIconSprite(), m_captureButtonColor, s_captureButtonSize, hideLabel: true);
            }

            StyleCircleButton("Cancel", ScanUiSpriteFactory.GetCancelIconSprite(), m_secondaryButtonColor, s_secondaryButtonSize, hideLabel: true);
        }

        private static void SetGalleryButtonVisible(bool visible)
        {
            var galleryButton = ScanSceneUiLookup.Find("GalleryButton");
            if (galleryButton != null)
            {
                galleryButton.SetActive(visible);
            }
        }

        private static void ApplyLightingGuidanceAtTop()
        {
            var canvasRoot = GameObject.Find("ScanGuidanceUI")?.transform;
            if (canvasRoot == null)
            {
                return;
            }

            var lightingLabel = GameObject.Find("Lighting Label");
            var panel = EnsureGuidancePanel(LightingPanelName, canvasRoot);
            if (lightingLabel != null)
            {
                lightingLabel.transform.SetParent(panel, false);
            }

            var topInset = Application.isPlaying ? Screen.height - Screen.safeArea.yMax : 0f;
            panel.anchorMin = new Vector2(0.5f, 1f);
            panel.anchorMax = new Vector2(0.5f, 1f);
            panel.pivot = new Vector2(0.5f, 1f);
            panel.anchoredPosition = new Vector2(0f, -(topInset + TopSafeAreaPadding));
            panel.sizeDelta = s_topGuidanceSize;
            StyleGuidancePanel(panel);
            DisableAutoLayout(panel);
            ConfigureGuidanceLabel(
                lightingLabel?.GetComponent<RectTransform>(),
                s_topGuidanceSize.x,
                52f);
        }

        private static void ApplyDistanceGuidanceBelowFrame()
        {
            var canvasRoot = GameObject.Find("ScanGuidanceUI")?.transform;
            if (canvasRoot == null)
            {
                return;
            }

            var distanceLabel = GameObject.Find("Distance Label");
            var distanceSlider = GameObject.Find("Distance_Slider");
            var panel = EnsureGuidancePanel(DistancePanelName, canvasRoot);
            if (distanceLabel != null)
            {
                distanceLabel.transform.SetParent(panel, false);
            }

            if (distanceSlider != null)
            {
                distanceSlider.transform.SetParent(panel, false);
            }

            if (s_presentationMode == ScanGuidanceUiMode.LiveScan)
            {
                panel.anchorMin = new Vector2(0.5f, 0f);
                panel.anchorMax = new Vector2(0.5f, 0f);
                panel.pivot = new Vector2(0.5f, 0f);
                panel.anchoredPosition = new Vector2(
                    0f,
                    LiveDistanceGuidanceBottomOffset + ResolveBottomSafeAreaInset());
            }
            else
            {
                var frameRect = ScanTargetingFrame.Instance?.GetComponent<RectTransform>();
                if (frameRect != null)
                {
                    var frameBottom = frameRect.anchoredPosition.y - frameRect.sizeDelta.y * 0.5f;
                    panel.anchorMin = new Vector2(0.5f, 0.5f);
                    panel.anchorMax = new Vector2(0.5f, 0.5f);
                    panel.pivot = new Vector2(0.5f, 1f);
                    panel.anchoredPosition = new Vector2(0f, frameBottom - GuidanceGapBelowFrame);
                }
                else
                {
                    panel.anchorMin = new Vector2(0.5f, 0.5f);
                    panel.anchorMax = new Vector2(0.5f, 0.5f);
                    panel.pivot = new Vector2(0.5f, 1f);
                    panel.anchoredPosition = new Vector2(0f, -220f);
                }
            }

            panel.sizeDelta = s_distanceGuidanceSize;
            StyleGuidancePanel(panel);
            DisableAutoLayout(panel);
            ConfigureGuidanceLabel(
                distanceLabel?.GetComponent<RectTransform>(),
                s_distanceGuidanceSize.x,
                52f,
                s_distanceLabelPosition);
            ConfigureDistanceSlider(
                distanceSlider?.GetComponent<RectTransform>(),
                s_distanceGuidanceSize.x,
                s_distanceSliderY);
        }

        private static RectTransform EnsureGuidancePanel(string panelName, Transform parent)
        {
            var existing = GameObject.Find(panelName)?.GetComponent<RectTransform>();
            if (existing != null)
            {
                if (existing.parent != parent)
                {
                    existing.SetParent(parent, false);
                }

                return existing;
            }

            var panelObject = new GameObject(
                panelName,
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(Image));
            panelObject.layer = parent.gameObject.layer;
            panelObject.transform.SetParent(parent, false);

            return panelObject.GetComponent<RectTransform>();
        }

        private static void DisableAutoLayout(RectTransform panel)
        {
            var layout = panel.GetComponent<VerticalLayoutGroup>();
            if (layout != null)
            {
                layout.enabled = false;
            }
        }

        private static void StyleGuidancePanel(RectTransform panel)
        {
            var panelImage = panel.GetComponent<Image>();
            if (panelImage == null)
            {
                return;
            }

            panelImage.color = new Color(0.05f, 0.05f, 0.05f, 0.72f);
            panelImage.raycastTarget = false;
        }

        private static void ConfigureGuidanceLabel(
            RectTransform labelRect,
            float panelWidth,
            float height,
            Vector2? anchoredPosition = null)
        {
            if (labelRect == null)
            {
                return;
            }

            var labelWidth = Mathf.Max(panelWidth - GuidanceHorizontalPadding, 200f);
            labelRect.anchorMin = new Vector2(0.5f, 0.5f);
            labelRect.anchorMax = new Vector2(0.5f, 0.5f);
            labelRect.pivot = new Vector2(0.5f, 0.5f);
            labelRect.sizeDelta = new Vector2(labelWidth, height);
            labelRect.anchoredPosition = anchoredPosition ?? Vector2.zero;

            var label = labelRect.GetComponent<TextMeshProUGUI>();
            if (label != null)
            {
                label.alignment = TextAlignmentOptions.Center;
                label.verticalAlignment = VerticalAlignmentOptions.Middle;
                label.enableWordWrapping = true;
            }
        }

        private static void ConfigureDistanceSlider(
            RectTransform sliderRect,
            float panelWidth,
            float yOffset)
        {
            if (sliderRect == null)
            {
                return;
            }

            var sliderWidth = Mathf.Max(panelWidth - GuidanceHorizontalPadding, 200f);
            sliderRect.anchorMin = new Vector2(0.5f, 0.5f);
            sliderRect.anchorMax = new Vector2(0.5f, 0.5f);
            sliderRect.pivot = new Vector2(0.5f, 0.5f);
            sliderRect.sizeDelta = new Vector2(sliderWidth, 36f);
            sliderRect.anchoredPosition = new Vector2(0f, yOffset);
        }

        private static void EnsureGalleryButton()
        {
            if (ScanSceneUiLookup.Find("GalleryButton") != null)
            {
                return;
            }

            var torchButton = ScanSceneUiLookup.Find("TorchButton") ?? GameObject.Find("TorchButton");
            if (torchButton == null)
            {
                return;
            }

            var galleryObject = new GameObject(
                "GalleryButton",
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(Image),
                typeof(Button));
            galleryObject.layer = torchButton.layer;
            galleryObject.transform.SetParent(torchButton.transform.parent, false);
            galleryObject.transform.SetSiblingIndex(torchButton.transform.GetSiblingIndex());

            var torchRect = torchButton.GetComponent<RectTransform>();
            var galleryRect = galleryObject.GetComponent<RectTransform>();
            galleryRect.anchorMin = torchRect.anchorMin;
            galleryRect.anchorMax = torchRect.anchorMax;
            galleryRect.pivot = torchRect.pivot;
            galleryRect.sizeDelta = torchRect.sizeDelta;
            galleryRect.anchoredPosition = s_staticGalleryPosition;

            var galleryImage = galleryObject.GetComponent<Image>();
            var torchImage = torchButton.GetComponent<Image>();
            if (torchImage != null)
            {
                galleryImage.sprite = torchImage.sprite;
                galleryImage.type = torchImage.type;
                galleryImage.color = torchImage.color;
            }

            var galleryButton = galleryObject.GetComponent<Button>();
            var torchButtonComponent = torchButton.GetComponent<Button>();
            if (torchButtonComponent != null)
            {
                galleryButton.transition = torchButtonComponent.transition;
                galleryButton.targetGraphic = galleryImage;
            }

            Object.FindAnyObjectByType<SkinCaptureController>()?.NotifyPresentationApplied();
        }

        private static void ApplyDisclaimerPresentation()
        {
            var disclaimerPanel = ScanSceneUiLookup.Find(DisclaimerPanelName);
            if (disclaimerPanel == null)
            {
                Debug.LogWarning(
                    "[ScanCaptureUiStyler] DisclaimerPanel is missing from ScanGuidanceUI.");
                return;
            }

            var panelRect = disclaimerPanel.GetComponent<RectTransform>();
            if (panelRect != null)
            {
                panelRect.anchorMin = new Vector2(0f, 0f);
                panelRect.anchorMax = new Vector2(1f, 0f);
                panelRect.pivot = new Vector2(0.5f, 0.5f);
                panelRect.anchoredPosition = new Vector2(
                    0f,
                    DisclaimerBottomOffset + ResolveBottomSafeAreaInset());
                panelRect.sizeDelta = new Vector2(-48f, DisclaimerHeight);
            }

            var panelImage = disclaimerPanel.GetComponent<Image>();
            if (panelImage != null)
            {
                panelImage.raycastTarget = false;
            }

            foreach (var legacyText in disclaimerPanel.GetComponentsInChildren<Text>(true))
            {
                legacyText.text = DisclaimerText;
                legacyText.fontSize = 26;
                legacyText.alignment = TextAnchor.MiddleCenter;
                legacyText.horizontalOverflow = HorizontalWrapMode.Wrap;
                legacyText.verticalOverflow = VerticalWrapMode.Truncate;
                legacyText.raycastTarget = false;
            }

            foreach (var tmpText in disclaimerPanel.GetComponentsInChildren<TextMeshProUGUI>(true))
            {
                tmpText.text = DisclaimerText;
                tmpText.fontSize = 26f;
                tmpText.alignment = TextAlignmentOptions.Center;
                tmpText.verticalAlignment = VerticalAlignmentOptions.Middle;
                tmpText.textWrappingMode = TextWrappingModes.Normal;
                tmpText.overflowMode = TextOverflowModes.Truncate;
                tmpText.raycastTarget = false;
            }
        }

        private static Vector2 AddBottomInset(Vector2 position)
        {
            position.y += ResolveBottomSafeAreaInset();
            return position;
        }

        private static float ResolveBottomSafeAreaInset()
        {
            if (!Application.isPlaying)
            {
                return 0f;
            }

            var canvas = ScanSceneUiLookup.Find("ScanGuidanceUI")?.GetComponent<Canvas>();
            var scaleFactor = canvas != null ? Mathf.Max(canvas.scaleFactor, 0.01f) : 1f;
            return Mathf.Max(0f, Screen.safeArea.yMin / scaleFactor);
        }

        private static Vector2 ResolveGalleryPosition(Vector2 torchPosition)
        {
            return new Vector2(s_staticGalleryPosition.x, torchPosition.y);
        }

        private static void ApplyBottomAnchoredLayout(
            string objectName,
            Vector2 anchoredPosition,
            Vector2 size)
        {
            var rect = ScanSceneUiLookup.Find(objectName)?.GetComponent<RectTransform>();
            if (rect == null)
            {
                return;
            }

            rect.anchorMin = new Vector2(0.5f, 0f);
            rect.anchorMax = new Vector2(0.5f, 0f);
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.anchoredPosition = anchoredPosition;
            rect.sizeDelta = size;
        }

        private static void ConfigureDistanceIndicator()
        {
            var slider = GameObject.Find("Distance_Slider")?.GetComponent<Slider>();
            if (slider != null)
            {
                slider.interactable = false;
                slider.transition = Selectable.Transition.None;
            }

            var handle = slider?.handleRect?.GetComponent<Image>();
            if (handle != null)
            {
                handle.enabled = false;
            }
        }

        private void StyleStopSaveButton(string objectName, Color backgroundColor)
        {
            var buttonObject = ScanSceneUiLookup.Find(objectName);
            if (buttonObject == null)
            {
                return;
            }

            var rect = buttonObject.GetComponent<RectTransform>();
            if (rect != null)
            {
                rect.sizeDelta = s_liveStopSaveSize;
            }

            var image = buttonObject.GetComponent<Image>();
            if (image != null)
            {
                image.sprite = ScanUiSpriteFactory.GetPillSprite();
                image.type = Image.Type.Sliced;
                image.color = backgroundColor;
                image.preserveAspect = false;
                image.raycastTarget = true;
            }

            // Hide shutter icon while the centre control is the live Stop & Save pill.
            // StyleCircleButton must re-enable this when returning to static capture.
            var captureIconTransform = buttonObject.transform.Find("CaptureIcon");
            if (captureIconTransform != null)
            {
                captureIconTransform.gameObject.SetActive(false);
                var captureIcon = captureIconTransform.GetComponent<Image>();
                if (captureIcon != null)
                {
                    captureIcon.enabled = false;
                    captureIcon.raycastTarget = false;
                }
            }

            HideNonActionLabels(buttonObject);
            EnsureCaptureActionLabel(buttonObject.transform);

            var button = buttonObject.GetComponent<Button>();
            if (button != null && image != null)
            {
                button.targetGraphic = image;
                button.interactable = true;
            }
        }

        private static void HideNonActionLabels(GameObject buttonObject)
        {
            foreach (var legacyText in buttonObject.GetComponentsInChildren<Text>(true))
            {
                legacyText.gameObject.SetActive(legacyText.gameObject.name == "CaptureActionLabel");
            }

            foreach (var tmpText in buttonObject.GetComponentsInChildren<TextMeshProUGUI>(true))
            {
                tmpText.gameObject.SetActive(tmpText.gameObject.name == "CaptureActionLabel");
            }
        }

        private static void EnsureCaptureActionLabel(Transform buttonTransform)
        {
            var labelTransform = buttonTransform.Find("CaptureActionLabel");
            GameObject labelObject;
            if (labelTransform != null)
            {
                labelObject = labelTransform.gameObject;
            }
            else
            {
                labelObject = new GameObject(
                    "CaptureActionLabel",
                    typeof(RectTransform),
                    typeof(CanvasRenderer),
                    typeof(TextMeshProUGUI));
                labelObject.layer = buttonTransform.gameObject.layer;
                labelObject.transform.SetParent(buttonTransform, false);

                var rect = labelObject.GetComponent<RectTransform>();
                rect.anchorMin = Vector2.zero;
                rect.anchorMax = Vector2.one;
                rect.offsetMin = Vector2.zero;
                rect.offsetMax = Vector2.zero;
            }

            labelObject.SetActive(true);

            var label = labelObject.GetComponent<TextMeshProUGUI>();
            label.text = "Stop & Save";
            label.fontSize = 34f;
            label.fontStyle = FontStyles.Bold;
            label.alignment = TextAlignmentOptions.Center;
            label.verticalAlignment = VerticalAlignmentOptions.Middle;
            label.color = Color.white;
            label.enableWordWrapping = false;
            label.raycastTarget = false;
        }

        private void StyleCircleButton(
            string objectName,
            Sprite iconSprite,
            Color backgroundColor,
            Vector2 size,
            bool hideLabel)
        {
            var buttonObject = ScanSceneUiLookup.Find(objectName);
            if (buttonObject == null)
            {
                return;
            }

            var rect = buttonObject.GetComponent<RectTransform>();
            if (rect != null)
            {
                rect.sizeDelta = size;
            }

            var image = buttonObject.GetComponent<Image>();
            if (image != null)
            {
                image.sprite = ScanUiSpriteFactory.GetCircleSprite();
                image.type = Image.Type.Simple;
                image.color = backgroundColor;
                image.preserveAspect = true;
            }

            if (hideLabel)
            {
                foreach (var legacyText in buttonObject.GetComponentsInChildren<Text>(true))
                {
                    legacyText.gameObject.SetActive(false);
                }

                foreach (var tmpText in buttonObject.GetComponentsInChildren<TextMeshProUGUI>(true))
                {
                    tmpText.gameObject.SetActive(false);
                }
            }

            // Live Stop & Save disables CaptureIcon; always restore it for circle buttons.
            var iconPadding = Mathf.Max(18f, size.x * 0.2f);
            var iconObjectName = $"{objectName}Icon";
            var existingIcon = buttonObject.transform.Find(iconObjectName);
            var iconRect = existingIcon != null
                ? existingIcon.GetComponent<RectTransform>()
                : CreateIconChild(buttonObject.transform, iconObjectName);

            iconRect.gameObject.SetActive(true);
            var iconImage = iconRect.GetComponent<Image>() ?? iconRect.gameObject.AddComponent<Image>();
            iconImage.enabled = true;
            iconImage.sprite = iconSprite;
            iconImage.color = Color.white;
            iconImage.raycastTarget = false;
            iconImage.preserveAspect = true;
            iconRect.anchorMin = Vector2.zero;
            iconRect.anchorMax = Vector2.one;
            iconRect.offsetMin = new Vector2(iconPadding, iconPadding);
            iconRect.offsetMax = new Vector2(-iconPadding, -iconPadding);

            if (objectName == "Capture")
            {
                RestoreStaticCaptureActionChrome(buttonObject.transform);
            }
        }

        private static void RestoreStaticCaptureActionChrome(Transform buttonTransform)
        {
            buttonTransform.gameObject.SetActive(true);

            var actionLabel = buttonTransform.Find("CaptureActionLabel");
            if (actionLabel != null)
            {
                actionLabel.gameObject.SetActive(false);
            }

            var button = buttonTransform.GetComponent<Button>();
            var background = buttonTransform.GetComponent<Image>();
            if (button != null && background != null)
            {
                button.targetGraphic = background;
                background.enabled = true;
                background.raycastTarget = true;
            }
        }

        private static RectTransform CreateIconChild(Transform parent, string iconObjectName)
        {
            var iconObject = new GameObject(iconObjectName, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            iconObject.transform.SetParent(parent, false);
            return iconObject.GetComponent<RectTransform>();
        }
    }
}

using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Applies safe-area layout and circular icon styling to the scan overlay UI.
    /// </summary>
    public sealed class ScanCaptureUiStyler : MonoBehaviour
    {
        private const float TopSafeAreaPadding = 12f;
        private static readonly Vector2 s_secondaryButtonSize = new Vector2(130f, 130f);
        private static readonly Vector2 s_captureButtonSize = new Vector2(150f, 150f);

        [SerializeField] private Color m_captureButtonColor = new Color(0.67f, 0.53f, 0.43f, 0.96f);
        [SerializeField] private Color m_secondaryButtonColor = new Color(0.12f, 0.12f, 0.12f, 0.82f);

        private void Awake()
        {
            Apply();
        }

        public void Apply()
        {
            ApplyGuidanceSafeArea();
            ApplyDisclaimerTextAlignment();
            ConfigureDistanceIndicator();
            ApplyBottomAnchoredLayout(
                "TorchButton",
                new Vector2(-160f, 170f),
                s_secondaryButtonSize);
            ApplyBottomAnchoredLayout(
                "Cancel",
                new Vector2(160f, 170f),
                s_secondaryButtonSize);
            ApplyBottomAnchoredLayout(
                "Capture",
                new Vector2(0f, 170f),
                s_captureButtonSize);

            StyleCircleButton("TorchButton", ScanUiSpriteFactory.GetTorchIconSprite(), m_secondaryButtonColor, s_secondaryButtonSize, hideLabel: true);
            StyleCircleButton("Capture", ScanUiSpriteFactory.GetCaptureIconSprite(), m_captureButtonColor, s_captureButtonSize, hideLabel: true);
            StyleCircleButton("Cancel", ScanUiSpriteFactory.GetCancelIconSprite(), m_secondaryButtonColor, s_secondaryButtonSize, hideLabel: true);
        }

        private static void ApplyDisclaimerTextAlignment()
        {
            var disclaimerPanel = GameObject.Find("DisclaimerPanel");
            if (disclaimerPanel == null)
            {
                return;
            }

            foreach (var legacyText in disclaimerPanel.GetComponentsInChildren<Text>(true))
            {
                legacyText.alignment = TextAnchor.MiddleCenter;
            }

            foreach (var tmpText in disclaimerPanel.GetComponentsInChildren<TextMeshProUGUI>(true))
            {
                tmpText.alignment = TextAlignmentOptions.Center;
                tmpText.verticalAlignment = VerticalAlignmentOptions.Middle;
            }
        }

        private static void ApplyBottomAnchoredLayout(
            string objectName,
            Vector2 anchoredPosition,
            Vector2 size)
        {
            var rect = GameObject.Find(objectName)?.GetComponent<RectTransform>();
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

        private static void ApplyGuidanceSafeArea()
        {
            var panel = GameObject.Find("GuidancePanel")?.GetComponent<RectTransform>();
            if (panel == null)
            {
                return;
            }

            var topInset = Screen.height - Screen.safeArea.yMax;
            panel.anchorMin = new Vector2(0.5f, 1f);
            panel.anchorMax = new Vector2(0.5f, 1f);
            panel.pivot = new Vector2(0.5f, 1f);
            panel.anchoredPosition = new Vector2(0f, -(topInset + TopSafeAreaPadding));
            panel.sizeDelta = new Vector2(920f, 210f);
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

        private void StyleCircleButton(
            string objectName,
            Sprite iconSprite,
            Color backgroundColor,
            Vector2 size,
            bool hideLabel)
        {
            var buttonObject = GameObject.Find(objectName);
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

            var iconPadding = Mathf.Max(18f, size.x * 0.2f);
            var iconObjectName = $"{objectName}Icon";
            var existingIcon = buttonObject.transform.Find(iconObjectName);
            var iconRect = existingIcon != null
                ? existingIcon.GetComponent<RectTransform>()
                : CreateIconChild(buttonObject.transform, iconObjectName);

            var iconImage = iconRect.GetComponent<Image>() ?? iconRect.gameObject.AddComponent<Image>();
            iconImage.sprite = iconSprite;
            iconImage.color = Color.white;
            iconImage.raycastTarget = false;
            iconImage.preserveAspect = true;
            iconRect.anchorMin = Vector2.zero;
            iconRect.anchorMax = Vector2.one;
            iconRect.offsetMin = new Vector2(iconPadding, iconPadding);
            iconRect.offsetMax = new Vector2(-iconPadding, -iconPadding);
        }

        private static RectTransform CreateIconChild(Transform parent, string iconObjectName)
        {
            var iconObject = new GameObject(iconObjectName, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            iconObject.transform.SetParent(parent, false);
            return iconObject.GetComponent<RectTransform>();
        }
    }
}

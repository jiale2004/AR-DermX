using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Modal reminder used for non-blocking capture guidance (lighting/distance)
    /// and post-capture focus failures.
    /// </summary>
    public sealed class CaptureConditionReminderPopup : MonoBehaviour
    {
        private const string RootName = "CaptureConditionReminderPopup";
        private static readonly Color s_backdropColor = new Color(0f, 0f, 0f, 0.55f);
        private static readonly Color s_panelColor = new Color(0.07f, 0.09f, 0.14f, 0.96f);
        private static readonly Color s_primaryButtonColor = new Color(0.26f, 0.45f, 0.85f, 1f);

        private TextMeshProUGUI m_titleLabel;
        private TextMeshProUGUI m_messageLabel;
        private Button m_primaryButton;
        private Button m_secondaryButton;
        private TextMeshProUGUI m_primaryButtonLabel;
        private TextMeshProUGUI m_secondaryButtonLabel;
        private Action m_onPrimary;
        private Action m_onSecondary;

        public static CaptureConditionReminderPopup EnsureOnCanvas(Transform canvasRoot)
        {
            if (canvasRoot == null)
            {
                return null;
            }

            var existing = canvasRoot.Find(RootName)?.GetComponent<CaptureConditionReminderPopup>();
            if (existing != null)
            {
                return existing;
            }

            var rootObject = new GameObject(
                RootName,
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(Image),
                typeof(CaptureConditionReminderPopup));
            rootObject.layer = canvasRoot.gameObject.layer;
            rootObject.transform.SetParent(canvasRoot, false);
            rootObject.transform.SetAsLastSibling();

            var popup = rootObject.GetComponent<CaptureConditionReminderPopup>();
            popup.BuildLayout();
            popup.Hide();
            return popup;
        }

        public bool IsVisible => gameObject.activeSelf;

        public void ShowReminder(
            string title,
            string message,
            string primaryLabel,
            Action onPrimary,
            string secondaryLabel = null,
            Action onSecondary = null)
        {
            EnsureBuilt();
            m_titleLabel.text = title ?? string.Empty;
            m_messageLabel.text = message ?? string.Empty;
            m_primaryButtonLabel.text = string.IsNullOrWhiteSpace(primaryLabel)
                ? "Continue"
                : primaryLabel;
            m_onPrimary = onPrimary;
            m_onSecondary = onSecondary;

            var showSecondary = !string.IsNullOrWhiteSpace(secondaryLabel);
            m_secondaryButton.gameObject.SetActive(showSecondary);
            if (showSecondary)
            {
                m_secondaryButtonLabel.text = secondaryLabel;
            }

            gameObject.SetActive(true);
            transform.SetAsLastSibling();
        }

        public void ShowFocusFailure(string message, Action onDismiss = null)
        {
            ShowReminder(
                "Hold Steady",
                message ?? "Image is too blurry. Hold the phone steady and try again.",
                "OK",
                () =>
                {
                    Hide();
                    onDismiss?.Invoke();
                });
        }

        public void Hide()
        {
            m_onPrimary = null;
            m_onSecondary = null;
            gameObject.SetActive(false);
        }

        private void BuildLayout()
        {
            var root = GetComponent<RectTransform>();
            StretchFull(root);

            var backdrop = GetComponent<Image>();
            backdrop.color = s_backdropColor;
            backdrop.raycastTarget = true;

            var panel = CreateRect("Panel", transform);
            panel.anchorMin = new Vector2(0.5f, 0.5f);
            panel.anchorMax = new Vector2(0.5f, 0.5f);
            panel.pivot = new Vector2(0.5f, 0.5f);
            panel.sizeDelta = new Vector2(520f, 340f);
            var panelImage = panel.gameObject.AddComponent<Image>();
            panelImage.color = s_panelColor;
            panelImage.raycastTarget = true;

            m_titleLabel = CreateLabel(
                "Title",
                panel,
                new Vector2(0f, 1f),
                new Vector2(1f, 1f),
                new Vector2(0.5f, 1f),
                new Vector2(0f, -28f),
                new Vector2(0f, 52f),
                34f,
                FontStyles.Bold);
            m_titleLabel.rectTransform.offsetMin = new Vector2(24f, -80f);
            m_titleLabel.rectTransform.offsetMax = new Vector2(-24f, -20f);

            m_messageLabel = CreateLabel(
                "Message",
                panel,
                Vector2.zero,
                Vector2.one,
                new Vector2(0.5f, 0.5f),
                Vector2.zero,
                Vector2.zero,
                28f,
                FontStyles.Normal);
            m_messageLabel.rectTransform.offsetMin = new Vector2(28f, 110f);
            m_messageLabel.rectTransform.offsetMax = new Vector2(-28f, -88f);

            m_secondaryButton = CreateButton(
                "SecondaryButton",
                panel,
                new Vector2(0.5f, 0f),
                new Vector2(-120f, 36f),
                new Vector2(180f, 64f),
                new Color(0.22f, 0.25f, 0.32f, 1f),
                out m_secondaryButtonLabel);
            m_secondaryButton.onClick.AddListener(HandleSecondaryPressed);

            m_primaryButton = CreateButton(
                "PrimaryButton",
                panel,
                new Vector2(0.5f, 0f),
                new Vector2(120f, 36f),
                new Vector2(180f, 64f),
                s_primaryButtonColor,
                out m_primaryButtonLabel);
            m_primaryButton.onClick.AddListener(HandlePrimaryPressed);
        }

        private void EnsureBuilt()
        {
            if (m_titleLabel == null || m_messageLabel == null || m_primaryButton == null)
            {
                BuildLayout();
            }
        }

        private void HandlePrimaryPressed()
        {
            var callback = m_onPrimary;
            Hide();
            callback?.Invoke();
        }

        private void HandleSecondaryPressed()
        {
            var callback = m_onSecondary;
            Hide();
            callback?.Invoke();
        }

        private static TextMeshProUGUI CreateLabel(
            string name,
            RectTransform parent,
            Vector2 anchorMin,
            Vector2 anchorMax,
            Vector2 pivot,
            Vector2 anchoredPosition,
            Vector2 sizeDelta,
            float fontSize,
            FontStyles style)
        {
            var labelObject = new GameObject(
                name,
                typeof(RectTransform),
                typeof(TextMeshProUGUI));
            labelObject.layer = parent.gameObject.layer;
            labelObject.transform.SetParent(parent, false);

            var rect = labelObject.GetComponent<RectTransform>();
            rect.anchorMin = anchorMin;
            rect.anchorMax = anchorMax;
            rect.pivot = pivot;
            rect.anchoredPosition = anchoredPosition;
            rect.sizeDelta = sizeDelta;

            var label = labelObject.GetComponent<TextMeshProUGUI>();
            label.fontSize = fontSize;
            label.fontStyle = style;
            label.alignment = TextAlignmentOptions.Center;
            label.color = Color.white;
            label.enableWordWrapping = true;
            label.raycastTarget = false;
            return label;
        }

        private static Button CreateButton(
            string name,
            RectTransform parent,
            Vector2 anchor,
            Vector2 anchoredPosition,
            Vector2 sizeDelta,
            Color background,
            out TextMeshProUGUI label)
        {
            var buttonObject = new GameObject(
                name,
                typeof(RectTransform),
                typeof(CanvasRenderer),
                typeof(Image),
                typeof(Button));
            buttonObject.layer = parent.gameObject.layer;
            buttonObject.transform.SetParent(parent, false);

            var rect = buttonObject.GetComponent<RectTransform>();
            rect.anchorMin = anchor;
            rect.anchorMax = anchor;
            rect.pivot = new Vector2(0.5f, 0f);
            rect.anchoredPosition = anchoredPosition;
            rect.sizeDelta = sizeDelta;

            var image = buttonObject.GetComponent<Image>();
            image.color = background;
            image.raycastTarget = true;

            var button = buttonObject.GetComponent<Button>();
            button.targetGraphic = image;

            label = CreateLabel(
                "Label",
                rect,
                Vector2.zero,
                Vector2.one,
                new Vector2(0.5f, 0.5f),
                Vector2.zero,
                Vector2.zero,
                26f,
                FontStyles.Bold);
            var labelRect = label.rectTransform;
            labelRect.offsetMin = Vector2.zero;
            labelRect.offsetMax = Vector2.zero;
            return button;
        }

        private static RectTransform CreateRect(string name, Transform parent)
        {
            var rectObject = new GameObject(name, typeof(RectTransform));
            rectObject.layer = parent.gameObject.layer;
            rectObject.transform.SetParent(parent, false);
            return rectObject.GetComponent<RectTransform>();
        }

        private static void StretchFull(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }
    }
}

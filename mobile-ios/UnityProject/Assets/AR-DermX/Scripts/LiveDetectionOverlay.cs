using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Draws YOLO bounding boxes and disease labels on the live scan view.
    /// Only real server-side detections are rendered; no placeholder band layout.
    /// </summary>
    public sealed class LiveDetectionOverlay : MonoBehaviour
    {
        private const int MaxLabels = 1;
        private const float LabelHeight = 34f;
        private const float LabelMinWidth = 180f;
        private const float LabelMaxWidth = 360f;
        private const float BorderThickness = 4f;

        private static readonly Color[] s_boxColors =
        {
            new Color(0.98f, 0.45f, 0.18f, 0.95f),
            new Color(0.95f, 0.32f, 0.58f, 0.95f),
            new Color(0.98f, 0.78f, 0.18f, 0.95f)
        };

        private static LiveDetectionOverlay s_instance;

        private RectTransform m_frameRoot;
        private RectTransform m_overlayRoot;
        private readonly List<DetectionLabelView> m_labelViews = new List<DetectionLabelView>(MaxLabels);
        private readonly List<SubBoxView> m_subBoxes = new List<SubBoxView>(MaxLabels);

        public static LiveDetectionOverlay Instance => s_instance;

        public static LiveDetectionOverlay EnsureOnCanvas(RectTransform canvasRoot)
        {
            if (canvasRoot == null)
            {
                return null;
            }

            if (s_instance != null && s_instance.m_frameRoot == canvasRoot)
            {
                return s_instance;
            }

            var existing = canvasRoot.Find("LiveDetectionOverlay");
            if (existing != null)
            {
                s_instance = existing.GetComponent<LiveDetectionOverlay>() ??
                             existing.gameObject.AddComponent<LiveDetectionOverlay>();
                s_instance.Initialize(canvasRoot);
                return s_instance;
            }

            var overlayObject = new GameObject(
                "LiveDetectionOverlay",
                typeof(RectTransform));
            overlayObject.transform.SetParent(canvasRoot, false);
            var buttonSiblingIndex = Mathf.Max(canvasRoot.childCount - 4, 0);
            overlayObject.transform.SetSiblingIndex(buttonSiblingIndex);
            s_instance = overlayObject.AddComponent<LiveDetectionOverlay>();
            s_instance.Initialize(canvasRoot);
            return s_instance;
        }

        [System.Obsolete("Use EnsureOnCanvas for full-screen live overlays.")]
        public static LiveDetectionOverlay EnsureOnFrame(RectTransform frameRoot)
        {
            return EnsureOnCanvas(frameRoot);
        }

        private void Awake()
        {
            m_overlayRoot = GetComponent<RectTransform>();
            s_instance = this;
        }

        private void OnDestroy()
        {
            if (s_instance == this)
            {
                s_instance = null;
            }
        }

        public void Clear()
        {
            if (m_overlayRoot != null)
            {
                m_overlayRoot.gameObject.SetActive(false);
            }

            for (var i = 0; i < m_labelViews.Count; i++)
            {
                m_labelViews[i].Root.SetActive(false);
            }

            for (var i = 0; i < m_subBoxes.Count; i++)
            {
                m_subBoxes[i].SetActive(false);
            }
        }

        public void ShowPredictions(IReadOnlyList<LivePredictionItem> predictions)
        {
            if (m_overlayRoot == null || predictions == null || predictions.Count == 0)
            {
                Clear();
                return;
            }

            EnsureVisuals();
            m_overlayRoot.gameObject.SetActive(true);
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);

            var count = Mathf.Min(predictions.Count, MaxLabels);
            for (var i = 0; i < count; i++)
            {
                var color = s_boxColors[i % s_boxColors.Length];
                var band = GetVerticalBand(count, i);
                ConfigureSubBox(m_subBoxes[i], band, color);
                ConfigureLabelForPrediction(m_labelViews[i], predictions[i], band, color);
            }

            HideUnusedVisuals(count);
        }

        public void ShowDetections(IReadOnlyList<LiveDetectionItem> detections)
        {
            if (m_overlayRoot == null || detections == null || detections.Count == 0)
            {
                Clear();
                return;
            }

            EnsureVisuals();
            m_overlayRoot.gameObject.SetActive(true);
            ScanTargetingFrame.Instance?.SetInstructionOverlayVisible(false);

            var shownCount = 0;
            var count = Mathf.Min(detections.Count, MaxLabels);
            for (var i = 0; i < count; i++)
            {
                var detection = detections[i];
                if (!detection.HasValidBox)
                {
                    continue;
                }

                var color = s_boxColors[shownCount % s_boxColors.Length];
                var band = GetNormalizedBand(detection);
                ConfigureSubBox(m_subBoxes[shownCount], band, color);
                ConfigureLabelForDetection(m_labelViews[shownCount], detection, band, color);
                shownCount++;
            }

            HideUnusedVisuals(shownCount);
        }

        private void HideUnusedVisuals(int count)
        {
            for (var i = count; i < m_labelViews.Count; i++)
            {
                m_labelViews[i].Root.SetActive(false);
            }

            for (var i = count; i < m_subBoxes.Count; i++)
            {
                m_subBoxes[i].SetActive(false);
            }
        }

        private void Initialize(RectTransform canvasRoot)
        {
            m_frameRoot = canvasRoot;
            m_overlayRoot = GetComponent<RectTransform>();
            StretchFull(m_overlayRoot);

            var blocker = m_overlayRoot.GetComponent<CanvasGroup>();
            if (blocker == null)
            {
                blocker = m_overlayRoot.gameObject.AddComponent<CanvasGroup>();
            }

            blocker.blocksRaycasts = false;
            blocker.interactable = false;

            EnsureVisuals();
            Clear();
        }

        private void EnsureVisuals()
        {
            if (m_overlayRoot == null)
            {
                return;
            }

            while (m_subBoxes.Count < MaxLabels)
            {
                m_subBoxes.Add(CreateSubBox($"DetectionBox_{m_subBoxes.Count}"));
            }

            while (m_labelViews.Count < MaxLabels)
            {
                m_labelViews.Add(CreateLabelView($"DetectionLabel_{m_labelViews.Count}"));
            }
        }

        private SubBoxView CreateSubBox(string name)
        {
            var root = new GameObject(name, typeof(RectTransform));
            root.transform.SetParent(m_overlayRoot, false);
            root.layer = LayerMask.NameToLayer("UI");

            var rect = root.GetComponent<RectTransform>();
            StretchFull(rect);

            return new SubBoxView(
                root,
                CreateBar(root.transform, "Top"),
                CreateBar(root.transform, "Bottom"),
                CreateBar(root.transform, "Left"),
                CreateBar(root.transform, "Right"));
        }

        private static Image CreateBar(Transform parent, string name)
        {
            var barObject = new GameObject(name, typeof(RectTransform), typeof(Image));
            barObject.transform.SetParent(parent, false);
            barObject.layer = LayerMask.NameToLayer("UI");
            var image = barObject.GetComponent<Image>();
            image.sprite = ScanUiSpriteFactory.GetCircleSprite();
            image.raycastTarget = false;
            return image;
        }

        private DetectionLabelView CreateLabelView(string name)
        {
            var root = new GameObject(name, typeof(RectTransform));
            root.transform.SetParent(m_overlayRoot, false);
            root.layer = LayerMask.NameToLayer("UI");

            var rect = root.GetComponent<RectTransform>();
            rect.pivot = new Vector2(0f, 1f);

            var background = new GameObject("Background", typeof(RectTransform), typeof(Image));
            background.transform.SetParent(root.transform, false);
            var backgroundRect = background.GetComponent<RectTransform>();
            StretchFull(backgroundRect);
            var backgroundImage = background.GetComponent<Image>();
            backgroundImage.sprite = ScanUiSpriteFactory.GetCircleSprite();
            backgroundImage.raycastTarget = false;

            var textObject = new GameObject(
                "Text",
                typeof(RectTransform),
                typeof(TextMeshProUGUI));
            textObject.transform.SetParent(root.transform, false);
            var textRect = textObject.GetComponent<RectTransform>();
            textRect.anchorMin = Vector2.zero;
            textRect.anchorMax = Vector2.one;
            textRect.offsetMin = new Vector2(10f, 4f);
            textRect.offsetMax = new Vector2(-10f, -4f);

            var label = textObject.GetComponent<TextMeshProUGUI>();
            label.fontSize = 20f;
            label.fontStyle = FontStyles.Bold;
            label.alignment = TextAlignmentOptions.MidlineLeft;
            label.color = Color.white;
            label.enableWordWrapping = false;
            label.overflowMode = TextOverflowModes.Ellipsis;
            label.raycastTarget = false;

            return new DetectionLabelView(root, rect, backgroundImage, label);
        }

        private static void ConfigureSubBox(SubBoxView box, VerticalBand band, Color color)
        {
            box.SetActive(true);
            box.Configure(band, color, BorderThickness);
        }

        private void ConfigureLabelForPrediction(
            DetectionLabelView view,
            LivePredictionItem prediction,
            VerticalBand band,
            Color color)
        {
            ConfigureLabel(view, $"{ShortenLabel(prediction.Label)} {prediction.ConfidencePercent:F0}%", band, color);
        }

        private void ConfigureLabelForDetection(
            DetectionLabelView view,
            LiveDetectionItem detection,
            VerticalBand band,
            Color color)
        {
            ConfigureLabel(
                view,
                $"In box: {ShortenLabel(detection.Label)} {detection.ConfidencePercent:F0}%",
                band,
                color);
        }

        private void ConfigureLabel(
            DetectionLabelView view,
            string text,
            VerticalBand band,
            Color color)
        {
            view.Root.SetActive(true);
            view.Background.color = color;
            view.Label.text = text;

            var preferredWidth = Mathf.Clamp(
                view.Label.preferredWidth + 24f,
                LabelMinWidth,
                LabelMaxWidth);
            view.Rect.anchorMin = new Vector2(band.MinX, band.MaxY);
            view.Rect.anchorMax = new Vector2(band.MinX, band.MaxY);
            view.Rect.pivot = new Vector2(0f, 1f);
            view.Rect.anchoredPosition = new Vector2(0f, 2f);
            view.Rect.sizeDelta = new Vector2(preferredWidth, LabelHeight);
        }

        private static VerticalBand GetNormalizedBand(LiveDetectionItem detection)
        {
            var halfWidth = detection.Width * 0.5f;
            var halfHeight = detection.Height * 0.5f;
            var minX = Mathf.Clamp01(detection.XCenter - halfWidth);
            var maxX = Mathf.Clamp01(detection.XCenter + halfWidth);
            var minY = Mathf.Clamp01(1f - (detection.YCenter + halfHeight));
            var maxY = Mathf.Clamp01(1f - (detection.YCenter - halfHeight));
            return new VerticalBand(minX, maxX, minY, maxY);
        }

        private static VerticalBand GetVerticalBand(int count, int index)
        {
            if (count <= 1)
            {
                return new VerticalBand(0f, 1f, 0f, 1f);
            }

            var slice = 1f / count;
            var minY = 1f - slice * (index + 1);
            var maxY = 1f - slice * index;
            return new VerticalBand(0f, 1f, minY, maxY);
        }

        private static string ShortenLabel(string label)
        {
            if (string.IsNullOrWhiteSpace(label))
            {
                return "unknown";
            }

            return label.Length <= 24 ? label : label.Substring(0, 21) + "...";
        }

        private static void StretchFull(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }

        private readonly struct VerticalBand
        {
            public VerticalBand(float minX, float maxX, float minY, float maxY)
            {
                MinX = minX;
                MaxX = maxX;
                MinY = minY;
                MaxY = maxY;
            }

            public float MinX { get; }
            public float MaxX { get; }
            public float MinY { get; }
            public float MaxY { get; }
        }

        private sealed class DetectionLabelView
        {
            public DetectionLabelView(
                GameObject root,
                RectTransform rect,
                Image background,
                TextMeshProUGUI label)
            {
                Root = root;
                Rect = rect;
                Background = background;
                Label = label;
            }

            public GameObject Root { get; }
            public RectTransform Rect { get; }
            public Image Background { get; }
            public TextMeshProUGUI Label { get; }
        }

        private sealed class SubBoxView
        {
            public SubBoxView(
                GameObject root,
                Image top,
                Image bottom,
                Image left,
                Image right)
            {
                Root = root;
                Top = top;
                Bottom = bottom;
                Left = left;
                Right = right;
            }

            public GameObject Root { get; }
            public Image Top { get; }
            public Image Bottom { get; }
            public Image Left { get; }
            public Image Right { get; }

            public void SetActive(bool active)
            {
                Root.SetActive(active);
            }

            public void Configure(VerticalBand band, Color color, float thickness)
            {
                var rootRect = Root.GetComponent<RectTransform>();
                rootRect.anchorMin = new Vector2(band.MinX, band.MinY);
                rootRect.anchorMax = new Vector2(band.MaxX, band.MaxY);
                rootRect.offsetMin = Vector2.zero;
                rootRect.offsetMax = Vector2.zero;

                Top.color = color;
                Bottom.color = color;
                Left.color = color;
                Right.color = color;

                ConfigureBar(Top.rectTransform, new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(0.5f, 1f), Vector2.zero, new Vector2(0f, thickness));
                ConfigureBar(Bottom.rectTransform, new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(0.5f, 0f), Vector2.zero, new Vector2(0f, thickness));
                ConfigureBar(Left.rectTransform, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(0f, 0.5f), Vector2.zero, new Vector2(thickness, 0f));
                ConfigureBar(Right.rectTransform, new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(1f, 0.5f), Vector2.zero, new Vector2(thickness, 0f));
            }

            private static void ConfigureBar(
                RectTransform rect,
                Vector2 anchorMin,
                Vector2 anchorMax,
                Vector2 pivot,
                Vector2 anchoredPosition,
                Vector2 sizeDelta)
            {
                rect.anchorMin = anchorMin;
                rect.anchorMax = anchorMax;
                rect.pivot = pivot;
                rect.anchoredPosition = anchoredPosition;
                rect.sizeDelta = sizeDelta;
            }
        }
    }
}

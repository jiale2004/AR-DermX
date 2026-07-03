using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Draws the centered skin-targeting frame and exposes screen-space bounds
    /// for distance sampling and cropped capture.
    /// </summary>
    public sealed class ScanTargetingFrame : MonoBehaviour
    {
        public const string RootObjectName = "TargetingFrame";

        private static readonly Color s_cornerColor = Color.white;
        private static readonly Color s_edgeColor = new Color(0.23f, 0.51f, 0.96f, 1f);
        private static readonly Color s_instructionPanelColor = new Color(0.05f, 0.05f, 0.05f, 0.72f);

        private static ScanTargetingFrame s_instance;

        [SerializeField] private Vector2 m_frameSize = new Vector2(680f, 680f);
        [SerializeField] private float m_verticalOffset = 72f;
        [SerializeField] private float m_cornerLength = 56f;
        [SerializeField] private float m_cornerThickness = 8f;
        [SerializeField] private float m_edgeSegmentLength = 72f;
        [SerializeField] private float m_edgeThickness = 8f;

        private RectTransform m_frameRoot;
        private GameObject m_instructionPanel;

        public static ScanTargetingFrame Instance => s_instance;

        public static ScanTargetingFrame EnsureExists(Transform parent)
        {
            if (s_instance != null)
            {
                return s_instance;
            }

            var existing = GameObject.Find(RootObjectName);
            if (existing != null)
            {
                s_instance = existing.GetComponent<ScanTargetingFrame>() ??
                             existing.AddComponent<ScanTargetingFrame>();
                s_instance.m_frameRoot = existing.GetComponent<RectTransform>();
                if (existing.transform.childCount == 0)
                {
                    s_instance.BuildVisuals();
                }

                return s_instance;
            }

            var rootObject = new GameObject(RootObjectName, typeof(RectTransform));
            rootObject.transform.SetParent(parent, false);
            rootObject.transform.SetAsFirstSibling();
            s_instance = rootObject.AddComponent<ScanTargetingFrame>();
            s_instance.BuildVisuals();
            return s_instance;
        }

        private void Awake()
        {
            s_instance = this;
            m_frameRoot = GetComponent<RectTransform>();
            CacheInstructionPanel();
            if (m_frameRoot.childCount == 0)
            {
                BuildVisuals();
            }
        }

        public void SetInstructionOverlayVisible(bool visible)
        {
            CacheInstructionPanel();
            if (m_instructionPanel != null)
            {
                m_instructionPanel.SetActive(visible);
            }
        }

        /// <summary>
        /// Hides the centered targeting chrome during full-screen live scan.
        /// </summary>
        public void SetFrameChromeVisible(bool visible)
        {
            if (m_frameRoot == null)
            {
                m_frameRoot = GetComponent<RectTransform>();
            }

            gameObject.SetActive(visible);
        }

        private void OnDestroy()
        {
            if (s_instance == this)
            {
                s_instance = null;
            }
        }

        public Rect GetFrameScreenRect()
        {
            if (m_frameRoot == null)
            {
                return BuildFallbackScreenRect();
            }

            var corners = new Vector3[4];
            m_frameRoot.GetWorldCorners(corners);
            var screenCamera = ResolveScreenCamera();

            var bottomLeft = RectTransformUtility.WorldToScreenPoint(screenCamera, corners[0]);
            var topLeft = RectTransformUtility.WorldToScreenPoint(screenCamera, corners[1]);
            var topRight = RectTransformUtility.WorldToScreenPoint(screenCamera, corners[2]);
            var bottomRight = RectTransformUtility.WorldToScreenPoint(screenCamera, corners[3]);

            var xMin = Mathf.Min(bottomLeft.x, topLeft.x, topRight.x, bottomRight.x);
            var xMax = Mathf.Max(bottomLeft.x, topLeft.x, topRight.x, bottomRight.x);
            var yMin = Mathf.Min(bottomLeft.y, topLeft.y, topRight.y, bottomRight.y);
            var yMax = Mathf.Max(bottomLeft.y, topLeft.y, topRight.y, bottomRight.y);
            return Rect.MinMaxRect(xMin, yMin, xMax, yMax);
        }

        private Camera ResolveScreenCamera()
        {
            var canvas = m_frameRoot.GetComponentInParent<Canvas>();
            if (canvas == null)
            {
                return null;
            }

            return canvas.renderMode == RenderMode.ScreenSpaceOverlay
                ? null
                : canvas.worldCamera != null ? canvas.worldCamera : Camera.main;
        }

        public Vector2 GetFrameCenterScreenPoint()
        {
            var rect = GetFrameScreenRect();
            return new Vector2(rect.x + rect.width * 0.5f, rect.y + rect.height * 0.5f);
        }

        public float GetGuidancePanelAnchorY()
        {
            return GetFrameScreenRect().yMin;
        }

        public IEnumerable<Vector2> GetDistanceSamplePoints(int gridSize = 3)
        {
            var rect = GetFrameScreenRect();
            var inset = Mathf.Min(rect.width, rect.height) * 0.12f;
            var sampleRect = new Rect(
                rect.xMin + inset,
                rect.yMin + inset,
                rect.width - inset * 2f,
                rect.height - inset * 2f);

            for (var row = 0; row < gridSize; row++)
            {
                for (var col = 0; col < gridSize; col++)
                {
                    var x = sampleRect.xMin + sampleRect.width * (col + 0.5f) / gridSize;
                    var y = sampleRect.yMin + sampleRect.height * (row + 0.5f) / gridSize;
                    yield return new Vector2(x, y);
                }
            }
        }

        private void BuildVisuals()
        {
            m_frameRoot = GetComponent<RectTransform>();
            if (m_frameRoot.childCount > 0)
            {
                return;
            }
            m_frameRoot.anchorMin = new Vector2(0.5f, 0.5f);
            m_frameRoot.anchorMax = new Vector2(0.5f, 0.5f);
            m_frameRoot.pivot = new Vector2(0.5f, 0.5f);
            m_frameRoot.anchoredPosition = new Vector2(0f, m_verticalOffset);
            m_frameRoot.sizeDelta = m_frameSize;

            ClearChildren(m_frameRoot);
            BuildCorner(m_frameRoot, "CornerTopLeft", new Vector2(0f, 1f), true, true);
            BuildCorner(m_frameRoot, "CornerTopRight", new Vector2(1f, 1f), false, true);
            BuildCorner(m_frameRoot, "CornerBottomLeft", new Vector2(0f, 0f), true, false);
            BuildCorner(m_frameRoot, "CornerBottomRight", new Vector2(1f, 0f), false, false);
            BuildEdgeSegment(m_frameRoot, "EdgeTop", new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), true);
            BuildEdgeSegment(m_frameRoot, "EdgeBottom", new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), true);
            BuildEdgeSegment(m_frameRoot, "EdgeLeft", new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), false);
            BuildEdgeSegment(m_frameRoot, "EdgeRight", new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), false);
            BuildInstructionOverlay(m_frameRoot);
        }

        private void BuildInstructionOverlay(RectTransform parent)
        {
            var panel = CreateRect("InstructionPanel", parent);
            m_instructionPanel = panel.gameObject;
            panel.anchorMin = new Vector2(0.5f, 0.5f);
            panel.anchorMax = new Vector2(0.5f, 0.5f);
            panel.pivot = new Vector2(0.5f, 0.5f);
            panel.sizeDelta = new Vector2(420f, 180f);

            var panelImage = panel.gameObject.AddComponent<Image>();
            panelImage.color = s_instructionPanelColor;
            panelImage.raycastTarget = false;

            var icon = CreateRect("GridIcon", panel);
            icon.anchorMin = icon.anchorMax = new Vector2(0.5f, 1f);
            icon.pivot = new Vector2(0.5f, 1f);
            icon.anchoredPosition = new Vector2(0f, -24f);
            icon.sizeDelta = new Vector2(56f, 56f);
            var iconImage = icon.gameObject.AddComponent<Image>();
            iconImage.sprite = ScanUiSpriteFactory.GetGridIconSprite();
            iconImage.color = Color.white;
            iconImage.raycastTarget = false;

            var labelObject = new GameObject(
                "InstructionLabel",
                typeof(RectTransform),
                typeof(TextMeshProUGUI));
            labelObject.transform.SetParent(panel, false);
            var labelRect = labelObject.GetComponent<RectTransform>();
            labelRect.anchorMin = new Vector2(0f, 0f);
            labelRect.anchorMax = new Vector2(1f, 1f);
            labelRect.offsetMin = new Vector2(24f, 24f);
            labelRect.offsetMax = new Vector2(-24f, -92f);

            var label = labelObject.GetComponent<TextMeshProUGUI>();
            label.text = "Position skin area within frame";
            label.fontSize = 30f;
            label.alignment = TextAlignmentOptions.Center;
            label.color = Color.white;
            label.raycastTarget = false;
        }

        private void BuildCorner(
            RectTransform parent,
            string name,
            Vector2 anchor,
            bool extendRight,
            bool extendUp)
        {
            var horizontalAnchor = extendRight ? new Vector2(0f, extendUp ? 1f : 0f) : new Vector2(1f, extendUp ? 1f : 0f);
            var horizontalPivot = horizontalAnchor;
            var horizontalPosition = extendRight
                ? new Vector2(m_cornerLength * 0.5f, extendUp ? -m_cornerThickness * 0.5f : m_cornerThickness * 0.5f)
                : new Vector2(-m_cornerLength * 0.5f, extendUp ? -m_cornerThickness * 0.5f : m_cornerThickness * 0.5f);

            var verticalAnchor = extendRight ? new Vector2(0f, extendUp ? 1f : 0f) : new Vector2(1f, extendUp ? 1f : 0f);
            var verticalPivot = verticalAnchor;
            var verticalPosition = extendUp
                ? new Vector2(extendRight ? m_cornerThickness * 0.5f : -m_cornerThickness * 0.5f, -m_cornerLength * 0.5f)
                : new Vector2(extendRight ? m_cornerThickness * 0.5f : -m_cornerThickness * 0.5f, m_cornerLength * 0.5f);

            var horizontal = CreateBar(
                $"{name}_H",
                parent,
                new Vector2(m_cornerLength, m_cornerThickness),
                horizontalAnchor,
                horizontalPivot,
                horizontalPosition,
                s_cornerColor);

            var vertical = CreateBar(
                $"{name}_V",
                parent,
                new Vector2(m_cornerThickness, m_cornerLength),
                verticalAnchor,
                verticalPivot,
                verticalPosition,
                s_cornerColor);

            horizontal.raycastTarget = false;
            vertical.raycastTarget = false;
        }

        private void BuildEdgeSegment(
            RectTransform parent,
            string name,
            Vector2 anchor,
            Vector2 pivot,
            bool horizontal)
        {
            var size = horizontal
                ? new Vector2(m_edgeSegmentLength, m_edgeThickness)
                : new Vector2(m_edgeThickness, m_edgeSegmentLength);
            CreateBar(name, parent, size, anchor, pivot, Vector2.zero, s_edgeColor).raycastTarget = false;
        }

        private static Image CreateBar(
            string name,
            RectTransform parent,
            Vector2 size,
            Vector2 anchor,
            Vector2 pivot,
            Vector2 anchoredPosition,
            Color color)
        {
            var rect = CreateRect(name, parent);
            rect.anchorMin = rect.anchorMax = anchor;
            rect.pivot = pivot;
            rect.anchoredPosition = anchoredPosition;
            rect.sizeDelta = size;

            var image = rect.gameObject.AddComponent<Image>();
            image.color = color;
            return image;
        }

        private static RectTransform CreateRect(string name, Transform parent)
        {
            var rectObject = new GameObject(name, typeof(RectTransform));
            rectObject.transform.SetParent(parent, false);
            return rectObject.GetComponent<RectTransform>();
        }

        private void CacheInstructionPanel()
        {
            if (m_instructionPanel != null)
            {
                return;
            }

            var frameRoot = m_frameRoot != null ? m_frameRoot : GetComponent<RectTransform>();
            if (frameRoot == null)
            {
                return;
            }

            var existing = frameRoot.Find("InstructionPanel");
            if (existing != null)
            {
                m_instructionPanel = existing.gameObject;
            }
        }

        private static void ClearChildren(RectTransform parent)
        {
            for (var i = parent.childCount - 1; i >= 0; i--)
            {
                Destroy(parent.GetChild(i).gameObject);
            }
        }

        private static Rect BuildFallbackScreenRect()
        {
            var size = Mathf.Min(Screen.width, Screen.height) * 0.62f;
            var x = (Screen.width - size) * 0.5f;
            var y = (Screen.height - size) * 0.5f + 72f;
            return new Rect(x, y, size, size);
        }
    }
}

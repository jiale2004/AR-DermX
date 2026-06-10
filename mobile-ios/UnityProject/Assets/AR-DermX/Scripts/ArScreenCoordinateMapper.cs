using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Maps overlay UI screen pixels into coordinates expected by ARFoundation raycasts.
    /// </summary>
    public sealed class ArScreenCoordinateMapper
    {
        private readonly Camera m_arCamera;

        public ArScreenCoordinateMapper(Camera arCamera)
        {
            m_arCamera = arCamera;
        }

        public Vector2 ToRaycastPoint(Vector2 uiScreenPoint)
        {
            if (m_arCamera == null || Screen.width <= 0f || Screen.height <= 0f)
            {
                return uiScreenPoint;
            }

            var pixelRect = m_arCamera.pixelRect;
            if (pixelRect.width <= 0f || pixelRect.height <= 0f)
            {
                return uiScreenPoint;
            }

            var normalized = new Vector2(
                uiScreenPoint.x / Screen.width,
                uiScreenPoint.y / Screen.height);

            return new Vector2(
                pixelRect.x + normalized.x * pixelRect.width,
                pixelRect.y + normalized.y * pixelRect.height);
        }
    }
}

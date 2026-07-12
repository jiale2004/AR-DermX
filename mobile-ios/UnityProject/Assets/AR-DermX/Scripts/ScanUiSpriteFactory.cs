using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Procedural UI sprites for the AR scan overlay (circles and simple icons).
    /// </summary>
    public static class ScanUiSpriteFactory
    {
        private static Sprite s_circleSprite;
        private static Sprite s_pillSprite;
        private static Sprite s_torchIconSprite;
        private static Sprite s_captureIconSprite;
        private static Sprite s_cancelIconSprite;
        private static Sprite s_galleryIconSprite;
        private static Sprite s_gridIconSprite;
        private static Sprite s_reticleSprite;

        public static Sprite GetCircleSprite()
        {
            if (s_circleSprite != null)
            {
                return s_circleSprite;
            }

            const int size = 128;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            var center = new Vector2(size * 0.5f, size * 0.5f);
            var radius = (size * 0.5f) - 2f;

            for (var y = 0; y < size; y++)
            {
                for (var x = 0; x < size; x++)
                {
                    var distance = Vector2.Distance(new Vector2(x, y), center);
                    texture.SetPixel(x, y, distance <= radius ? Color.white : Color.clear);
                }
            }

            texture.Apply();
            s_circleSprite = Sprite.Create(
                texture,
                new Rect(0f, 0f, size, size),
                new Vector2(0.5f, 0.5f),
                100f);
            return s_circleSprite;
        }

        /// <summary>
        /// Horizontal capsule sprite for M08 pill buttons (9-slice safe).
        /// </summary>
        public static Sprite GetPillSprite()
        {
            if (s_pillSprite != null)
            {
                return s_pillSprite;
            }

            const int width = 256;
            const int height = 64;
            var texture = new Texture2D(width, height, TextureFormat.RGBA32, false);
            Clear(texture);

            var rect = new Rect(1f, 1f, width - 2f, height - 2f);
            var radius = height * 0.5f - 1f;
            FillRoundedRectSolid(texture, rect, radius, Color.white);

            texture.Apply();
            var border = radius;
            s_pillSprite = Sprite.Create(
                texture,
                new Rect(0f, 0f, width, height),
                new Vector2(0.5f, 0.5f),
                100f,
                0,
                SpriteMeshType.FullRect,
                new Vector4(border, border, border, border));
            return s_pillSprite;
        }

        public static Sprite GetTorchIconSprite()
        {
            if (s_torchIconSprite != null)
            {
                return s_torchIconSprite;
            }

            var loadedSprite = Resources.Load<Sprite>("flashlight");
            if (loadedSprite != null)
            {
                s_torchIconSprite = loadedSprite;
                return s_torchIconSprite;
            }

            return CreateFallbackTorchIconSprite();
        }

        private static Sprite CreateFallbackTorchIconSprite()
        {
            const int size = 96;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            var bodyColor = new Color(1f, 0.92f, 0.55f, 1f);
            FillRect(texture, 40, 28, 16, 40, bodyColor);
            FillRect(texture, 34, 64, 28, 10, bodyColor);
            FillCircle(texture, new Vector2(48f, 24f), 10f, new Color(1f, 0.98f, 0.75f, 1f));
            DrawRay(texture, new Vector2(48f, 24f), new Vector2(48f, 4f), bodyColor, 3);
            DrawRay(texture, new Vector2(48f, 24f), new Vector2(30f, 10f), bodyColor, 2);
            DrawRay(texture, new Vector2(48f, 24f), new Vector2(66f, 10f), bodyColor, 2);

            texture.Apply();
            s_torchIconSprite = CreateSprite(texture);
            return s_torchIconSprite;
        }

        public static Sprite GetCaptureIconSprite()
        {
            if (s_captureIconSprite != null)
            {
                return s_captureIconSprite;
            }

            const int size = 96;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            DrawRing(texture, new Vector2(48f, 48f), 30f, 5f, Color.white);
            FillCircle(texture, new Vector2(48f, 48f), 20f, Color.white);

            texture.Apply();
            s_captureIconSprite = CreateSprite(texture);
            return s_captureIconSprite;
        }

        public static Sprite GetGalleryIconSprite()
        {
            if (s_galleryIconSprite != null)
            {
                return s_galleryIconSprite;
            }

            var loadedSprite = Resources.Load<Sprite>("gallery");
            if (loadedSprite != null)
            {
                s_galleryIconSprite = loadedSprite;
                return s_galleryIconSprite;
            }

            return CreateFallbackGalleryIconSprite();
        }

        private static Sprite CreateFallbackGalleryIconSprite()
        {
            const int size = 96;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            var lineColor = Color.white;

            DrawRoundedRectOutline(texture, new Rect(30f, 22f, 52f, 40f), 6f, 3f, lineColor);
            DrawRoundedRectOutline(texture, new Rect(24f, 28f, 52f, 40f), 6f, 3f, lineColor);
            DrawRoundedRectOutline(texture, new Rect(18f, 34f, 60f, 44f), 6f, 4f, lineColor);
            FillCircle(texture, new Vector2(68f, 44f), 5f, lineColor);
            DrawRay(texture, new Vector2(24f, 70f), new Vector2(52f, 52f), lineColor, 4);
            DrawRay(texture, new Vector2(52f, 52f), new Vector2(72f, 62f), lineColor, 4);

            texture.Apply();
            s_galleryIconSprite = CreateSprite(texture);
            return s_galleryIconSprite;
        }

        public static Sprite GetGridIconSprite()
        {
            if (s_gridIconSprite != null)
            {
                return s_gridIconSprite;
            }

            const int size = 96;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            var lineColor = Color.white;
            DrawRay(texture, new Vector2(24f, 24f), new Vector2(24f, 72f), lineColor, 4);
            DrawRay(texture, new Vector2(48f, 24f), new Vector2(48f, 72f), lineColor, 4);
            DrawRay(texture, new Vector2(72f, 24f), new Vector2(72f, 72f), lineColor, 4);
            DrawRay(texture, new Vector2(24f, 24f), new Vector2(72f, 24f), lineColor, 4);
            DrawRay(texture, new Vector2(24f, 48f), new Vector2(72f, 48f), lineColor, 4);
            DrawRay(texture, new Vector2(24f, 72f), new Vector2(72f, 72f), lineColor, 4);

            texture.Apply();
            s_gridIconSprite = CreateSprite(texture);
            return s_gridIconSprite;
        }

        public static Sprite GetReticleSprite()
        {
            if (s_reticleSprite != null)
            {
                return s_reticleSprite;
            }

            const int size = 256;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            var center = new Vector2(size * 0.5f, size * 0.5f);
            DrawRing(texture, center, size * 0.42f, 6f, Color.white);

            const float tickLength = 26f;
            DrawRay(texture, new Vector2(center.x, center.y + size * 0.42f - tickLength), new Vector2(center.x, center.y + size * 0.42f + tickLength), Color.white, 6);
            DrawRay(texture, new Vector2(center.x, center.y - size * 0.42f + tickLength), new Vector2(center.x, center.y - size * 0.42f - tickLength), Color.white, 6);
            DrawRay(texture, new Vector2(center.x + size * 0.42f - tickLength, center.y), new Vector2(center.x + size * 0.42f + tickLength, center.y), Color.white, 6);
            DrawRay(texture, new Vector2(center.x - size * 0.42f + tickLength, center.y), new Vector2(center.x - size * 0.42f - tickLength, center.y), Color.white, 6);

            texture.Apply();
            s_reticleSprite = CreateSprite(texture);
            return s_reticleSprite;
        }

        public static Sprite GetCancelIconSprite()
        {
            if (s_cancelIconSprite != null)
            {
                return s_cancelIconSprite;
            }

            const int size = 96;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Clear(texture);

            DrawRay(texture, new Vector2(30f, 30f), new Vector2(66f, 66f), Color.white, 6);
            DrawRay(texture, new Vector2(66f, 30f), new Vector2(30f, 66f), Color.white, 6);

            texture.Apply();
            s_cancelIconSprite = CreateSprite(texture);
            return s_cancelIconSprite;
        }

        private static Sprite CreateSprite(Texture2D texture)
        {
            return Sprite.Create(
                texture,
                new Rect(0f, 0f, texture.width, texture.height),
                new Vector2(0.5f, 0.5f),
                100f);
        }

        private static void Clear(Texture2D texture)
        {
            var pixels = new Color[texture.width * texture.height];
            texture.SetPixels(pixels);
        }

        private static void FillRoundedRectSolid(
            Texture2D texture,
            Rect rect,
            float radius,
            Color color)
        {
            var minX = Mathf.Max(0, Mathf.FloorToInt(rect.xMin));
            var maxX = Mathf.Min(texture.width - 1, Mathf.CeilToInt(rect.xMax));
            var minY = Mathf.Max(0, Mathf.FloorToInt(rect.yMin));
            var maxY = Mathf.Min(texture.height - 1, Mathf.CeilToInt(rect.yMax));

            for (var y = minY; y <= maxY; y++)
            {
                for (var x = minX; x <= maxX; x++)
                {
                    var point = new Vector2(x + 0.5f, y + 0.5f);
                    var distance = SignedDistanceToRoundedRect(point, rect, radius);
                    if (distance <= 0.5f)
                    {
                        texture.SetPixel(x, y, color);
                    }
                }
            }
        }

        private static void FillRect(Texture2D texture, int x, int y, int width, int height, Color color)
        {
            for (var row = y; row < y + height; row++)
            {
                for (var col = x; col < x + width; col++)
                {
                    if (col >= 0 && col < texture.width && row >= 0 && row < texture.height)
                    {
                        texture.SetPixel(col, row, color);
                    }
                }
            }
        }

        private static void FillCircle(Texture2D texture, Vector2 center, float radius, Color color)
        {
            var radiusSquared = radius * radius;
            var minX = Mathf.Max(0, Mathf.FloorToInt(center.x - radius));
            var maxX = Mathf.Min(texture.width - 1, Mathf.CeilToInt(center.x + radius));
            var minY = Mathf.Max(0, Mathf.FloorToInt(center.y - radius));
            var maxY = Mathf.Min(texture.height - 1, Mathf.CeilToInt(center.y + radius));

            for (var y = minY; y <= maxY; y++)
            {
                for (var x = minX; x <= maxX; x++)
                {
                    var delta = new Vector2(x - center.x, y - center.y);
                    if (delta.sqrMagnitude <= radiusSquared)
                    {
                        texture.SetPixel(x, y, color);
                    }
                }
            }
        }

        private static void DrawRing(
            Texture2D texture,
            Vector2 center,
            float radius,
            float thickness,
            Color color)
        {
            var outer = radius + thickness * 0.5f;
            var inner = radius - thickness * 0.5f;
            var minX = Mathf.Max(0, Mathf.FloorToInt(center.x - outer));
            var maxX = Mathf.Min(texture.width - 1, Mathf.CeilToInt(center.x + outer));
            var minY = Mathf.Max(0, Mathf.FloorToInt(center.y - outer));
            var maxY = Mathf.Min(texture.height - 1, Mathf.CeilToInt(center.y + outer));

            for (var y = minY; y <= maxY; y++)
            {
                for (var x = minX; x <= maxX; x++)
                {
                    var distance = Vector2.Distance(new Vector2(x, y), center);
                    if (distance <= outer && distance >= inner)
                    {
                        texture.SetPixel(x, y, color);
                    }
                }
            }
        }

        private static void DrawRoundedRectOutline(
            Texture2D texture,
            Rect rect,
            float cornerRadius,
            float thickness,
            Color color)
        {
            var minX = Mathf.Max(0, Mathf.FloorToInt(rect.xMin));
            var maxX = Mathf.Min(texture.width - 1, Mathf.CeilToInt(rect.xMax));
            var minY = Mathf.Max(0, Mathf.FloorToInt(rect.yMin));
            var maxY = Mathf.Min(texture.height - 1, Mathf.CeilToInt(rect.yMax));
            var halfThickness = thickness * 0.5f;

            for (var y = minY; y <= maxY; y++)
            {
                for (var x = minX; x <= maxX; x++)
                {
                    var point = new Vector2(x + 0.5f, y + 0.5f);
                    var distance = SignedDistanceToRoundedRect(point, rect, cornerRadius);
                    if (Mathf.Abs(distance) <= halfThickness)
                    {
                        texture.SetPixel(x, y, color);
                    }
                }
            }
        }

        private static float SignedDistanceToRoundedRect(Vector2 point, Rect rect, float radius)
        {
            var clampedRadius = Mathf.Min(radius, rect.width * 0.5f, rect.height * 0.5f);
            var center = rect.center;
            var halfSize = new Vector2(rect.width * 0.5f, rect.height * 0.5f) - new Vector2(clampedRadius, clampedRadius);
            var offset = new Vector2(
                Mathf.Abs(point.x - center.x) - halfSize.x,
                Mathf.Abs(point.y - center.y) - halfSize.y);

            var outside = new Vector2(Mathf.Max(offset.x, 0f), Mathf.Max(offset.y, 0f));
            var outsideDistance = outside.magnitude;
            var insideDistance = Mathf.Min(Mathf.Max(offset.x, offset.y), 0f);
            return outsideDistance + insideDistance - clampedRadius;
        }

        private static void DrawRay(
            Texture2D texture,
            Vector2 start,
            Vector2 end,
            Color color,
            int thickness)
        {
            var steps = Mathf.CeilToInt(Vector2.Distance(start, end));
            for (var step = 0; step <= steps; step++)
            {
                var t = steps == 0 ? 0f : step / (float)steps;
                var point = Vector2.Lerp(start, end, t);
                FillCircle(texture, point, thickness * 0.5f, color);
            }
        }
    }
}

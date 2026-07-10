using UnityEngine;

namespace ARDermX
{
    /// <summary>
    /// Client-side image quality checks used to block poor captures before upload.
    /// </summary>
    public sealed class CaptureImageQualityAssessor
    {
        /// <summary>
        /// Minimum Laplacian variance for an acceptably sharp frame.
        /// Tuned for ARKit RGB24 crops at typical phone resolutions.
        /// </summary>
        public const float DefaultMinimumFocusScore = 80f;

        public float AssessFocusScore(Texture2D texture)
        {
            if (texture == null || texture.width < 3 || texture.height < 3)
            {
                return 0f;
            }

            var pixels = texture.GetPixels32();
            var width = texture.width;
            var height = texture.height;
            var gray = new float[width * height];

            for (var i = 0; i < pixels.Length; i++)
            {
                var pixel = pixels[i];
                gray[i] = (0.299f * pixel.r) + (0.587f * pixel.g) + (0.114f * pixel.b);
            }

            double sum = 0.0;
            double sumSquares = 0.0;
            var count = 0;

            for (var y = 1; y < height - 1; y++)
            {
                for (var x = 1; x < width - 1; x++)
                {
                    var center = gray[(y * width) + x];
                    var laplacian =
                        (-4f * center)
                        + gray[(y * width) + (x - 1)]
                        + gray[(y * width) + (x + 1)]
                        + gray[((y - 1) * width) + x]
                        + gray[((y + 1) * width) + x];

                    sum += laplacian;
                    sumSquares += laplacian * laplacian;
                    count++;
                }
            }

            if (count == 0)
            {
                return 0f;
            }

            var mean = sum / count;
            var variance = (sumSquares / count) - (mean * mean);
            return (float)System.Math.Max(0.0, variance);
        }

        public bool IsFocusAcceptable(Texture2D texture, float minimumFocusScore)
        {
            return AssessFocusScore(texture) >= minimumFocusScore;
        }
    }
}

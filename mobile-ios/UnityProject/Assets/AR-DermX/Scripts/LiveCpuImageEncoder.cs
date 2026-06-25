using System;
using Unity.Collections;
using UnityEngine;
using UnityEngine.XR.ARSubsystems;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Converts the latest AR camera CPU image to a 224×224 JPEG for EfficientNet-B0 inference.
    /// </summary>
    public static class LiveCpuImageEncoder
    {
        public const int ModelInputSize = 224;
        private const int JpegQuality = 85;

        public static bool TryEncodeLatestFrame(
            UnityEngine.XR.ARFoundation.ARCameraManager cameraManager,
            out byte[] jpegBytes)
        {
            jpegBytes = Array.Empty<byte>();

            if (cameraManager == null || !cameraManager.enabled)
            {
                return false;
            }

            if (!cameraManager.TryAcquireLatestCpuImage(out var cpuImage))
            {
                return false;
            }

            using (cpuImage)
            {
                return TryConvertCpuImage(cpuImage, out jpegBytes);
            }
        }

        private static bool TryConvertCpuImage(XRCpuImage cpuImage, out byte[] jpegBytes)
        {
            jpegBytes = Array.Empty<byte>();

            if (cpuImage.width <= 0 || cpuImage.height <= 0)
            {
                return false;
            }

            var conversionParams = new XRCpuImage.ConversionParams
            {
                inputRect = new RectInt(0, 0, cpuImage.width, cpuImage.height),
                outputDimensions = new Vector2Int(ModelInputSize, ModelInputSize),
                outputFormat = TextureFormat.RGB24,
                transformation = XRCpuImage.Transformation.MirrorY
            };

            var bufferSize = cpuImage.GetConvertedDataSize(conversionParams);
            var buffer = new NativeArray<byte>(bufferSize, Allocator.Temp);
            Texture2D texture = null;

            try
            {
                cpuImage.Convert(conversionParams, buffer);
                texture = new Texture2D(ModelInputSize, ModelInputSize, TextureFormat.RGB24, false);
                texture.LoadRawTextureData(buffer);
                texture.Apply();

                jpegBytes = texture.EncodeToJPG(JpegQuality);
                return jpegBytes != null && jpegBytes.Length > 0;
            }
            catch (InvalidOperationException)
            {
                return false;
            }
            catch (ArgumentException)
            {
                return false;
            }
            finally
            {
                buffer.Dispose();
                if (texture != null)
                {
                    UnityEngine.Object.Destroy(texture);
                }
            }
        }
    }
}

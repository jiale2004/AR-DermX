using System;
using System.Runtime.InteropServices;
using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Thin P/Invoke surface from Unity C# to the iOS native bridge that posts
    /// notifications consumed by the Swift host application.
    /// </summary>
    public static class NativeCaptureBridge
    {
#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")]
        private static extern void ARDermXDeliverCapture(byte[] data, int length, string filename);

        [DllImport("__Internal")]
        private static extern void ARDermXDeliverCancel();

        [DllImport("__Internal")]
        private static extern void ARDermXDeliverLightingFailure();

        [DllImport("__Internal")]
        private static extern bool ARDermXSetDeviceTorch(bool enabled);

        [DllImport("__Internal")]
        private static extern void ARDermXRequestGalleryPicker();
#endif

        public static void DeliverCapture(byte[] jpegData, string filename)
        {
#if UNITY_IOS && !UNITY_EDITOR
            if (jpegData == null || jpegData.Length == 0)
            {
                return;
            }

            ARDermXDeliverCapture(jpegData, jpegData.Length, filename);
#else
            Debug.Log($"[NativeCaptureBridge] Capture stub ({jpegData?.Length ?? 0} bytes).");
#endif
        }

        public static void DeliverCancel()
        {
#if UNITY_IOS && !UNITY_EDITOR
            ARDermXDeliverCancel();
#else
            Debug.Log("[NativeCaptureBridge] Cancel stub.");
#endif
        }

        public static void DeliverLightingFailure()
        {
#if UNITY_IOS && !UNITY_EDITOR
            ARDermXDeliverLightingFailure();
#else
            Debug.Log("[NativeCaptureBridge] Lighting failure stub.");
#endif
        }

        public static bool SetDeviceTorch(bool enabled)
        {
#if UNITY_IOS && !UNITY_EDITOR
            return ARDermXSetDeviceTorch(enabled);
#else
            Debug.Log($"[NativeCaptureBridge] Torch stub ({(enabled ? "on" : "off")}).");
            return false;
#endif
        }

        public static void RequestGalleryPicker()
        {
#if UNITY_IOS && !UNITY_EDITOR
            ARDermXRequestGalleryPicker();
#else
            Debug.Log("[NativeCaptureBridge] Gallery picker stub.");
#endif
        }
    }
}

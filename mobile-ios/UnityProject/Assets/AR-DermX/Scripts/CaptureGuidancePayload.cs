using System;
using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Capture guidance payload mirrored from Swift `UnityCaptureGuidancePayload`.
    /// </summary>
    [Serializable]
    public sealed class CaptureGuidancePayload
    {
        public float minDistanceCm = 12f;
        public float maxDistanceCm = 20f;
        public bool enableTorchOnLaunch;
        public float minimumLightingScore = 0.25f;
        public float captureTimeoutSeconds = 120f;

        public static CaptureGuidancePayload CreateDefault()
        {
            return new CaptureGuidancePayload();
        }
    }
}

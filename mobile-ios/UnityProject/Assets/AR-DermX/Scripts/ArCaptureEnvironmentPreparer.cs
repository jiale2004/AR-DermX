using System.Collections;
using UnityEngine;
using UnityEngine.XR.ARFoundation;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Prepares ARKit rendering when Unity is embedded inside the Swift host application.
    /// </summary>
    public static class ArCaptureEnvironmentPreparer
    {
        public static IEnumerator Prepare(int waitFrames = 2)
        {
#if UNITY_IOS && !UNITY_EDITOR
            UnityEngine.XR.ARKit.Api.EnsureRootViewIsSetup();
#endif
            var cameraManager = Object.FindAnyObjectByType<ARCameraManager>();
            if (cameraManager != null)
            {
                cameraManager.requestedBackgroundRenderingMode = CameraBackgroundRenderingMode.AfterOpaques;
            }

            var session = Object.FindAnyObjectByType<ARSession>();
            if (session != null)
            {
                session.enabled = true;
                if (session.subsystem != null && session.subsystem.running)
                {
                    session.Reset();
                }
            }

            for (var frame = 0; frame < waitFrames; frame++)
            {
                yield return null;
            }
        }
    }
}

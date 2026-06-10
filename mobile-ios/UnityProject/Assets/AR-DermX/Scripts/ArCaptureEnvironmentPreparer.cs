using System.Collections;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using UnityEngine.XR.Management;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Prepares ARKit rendering when Unity is embedded inside the Swift host application.
    /// </summary>
    public static class ArCaptureEnvironmentPreparer
    {
#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal", EntryPoint = "UnityARKit_EnsureRootViewIsSetup")]
        private static extern void EnsureArKitRootViewIsSetup();
#endif

        public static IEnumerator Prepare(int waitFrames = 4)
        {
#if UNITY_IOS && !UNITY_EDITOR
            EnsureArKitRootViewIsSetup();
#endif
            EnsureXrSubsystemsRunning();

            var cameraManager = Object.FindAnyObjectByType<ARCameraManager>();
            if (cameraManager != null)
            {
                cameraManager.requestedBackgroundRenderingMode = CameraBackgroundRenderingMode.AfterOpaques;
            }

            var occlusionManager = Object.FindAnyObjectByType<AROcclusionManager>();
            if (occlusionManager == null && cameraManager != null)
            {
                occlusionManager = cameraManager.gameObject.AddComponent<AROcclusionManager>();
            }

            if (occlusionManager != null)
            {
                occlusionManager.enabled = true;
                occlusionManager.requestedEnvironmentDepthMode = EnvironmentDepthMode.Fastest;
            }

            var background = Object.FindAnyObjectByType<ARCameraBackground>();
            if (background != null && !background.enabled)
            {
                background.enabled = true;
            }

            var session = Object.FindAnyObjectByType<ARSession>();
            if (session != null)
            {
                session.enabled = false;
                yield return null;
                session.enabled = true;
            }

            for (var frame = 0; frame < waitFrames; frame++)
            {
                yield return null;
            }

#if UNITY_IOS && !UNITY_EDITOR
            Debug.Log($"[ArCaptureEnvironmentPreparer] ARSession.state={ARSession.state}");
#endif
        }

        public static void EnsureXrSubsystemsRunning()
        {
            var generalSettings = XRGeneralSettings.Instance;
            if (generalSettings == null || generalSettings.Manager == null)
            {
                Debug.LogWarning("[ArCaptureEnvironmentPreparer] XRGeneralSettings is unavailable.");
                return;
            }

            var manager = generalSettings.Manager;
            if (manager.activeLoader == null)
            {
                manager.InitializeLoaderSync();
            }

            if (manager.activeLoader == null)
            {
                Debug.LogError("[ArCaptureEnvironmentPreparer] ARKit XR loader failed to initialize.");
                return;
            }

            manager.StartSubsystems();
        }
    }
}

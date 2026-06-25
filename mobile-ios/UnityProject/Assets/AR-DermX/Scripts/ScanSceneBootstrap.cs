using UnityEngine;
using UnityEngine.SceneManagement;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Ensures the active scan scene has a capture controller without requiring
    /// manual Inspector wiring on first setup.
    /// </summary>
    public static class ScanSceneBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void EnsureCaptureControllerExistsOnSceneLoad()
        {
            EnsureCaptureControllerExists();
        }

        internal static void EnsureCaptureControllerExists()
        {
            if (SceneManager.GetActiveScene().name != "SkinScanScene")
            {
                return;
            }

            ArCaptureEnvironmentPreparer.EnsureXrSubsystemsRunning();
            var scanGuidanceUi = ScanSceneUiLookup.Find("ScanGuidanceUI");
            if (scanGuidanceUi != null && scanGuidanceUi.GetComponent<ScanCaptureUiStyler>() == null)
            {
                scanGuidanceUi.AddComponent<ScanCaptureUiStyler>();
            }

            if (Object.FindAnyObjectByType<SkinCaptureController>() != null)
            {
                return;
            }

            var controllerObject = new GameObject("ScanController");
            controllerObject.AddComponent<SkinCaptureController>();
        }
    }
}

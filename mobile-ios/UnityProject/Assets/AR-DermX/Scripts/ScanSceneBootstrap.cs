using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Ensures the active scan scene has a capture controller without requiring
    /// manual Inspector wiring on first setup.
    /// </summary>
    public static class ScanSceneBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void EnsureCaptureControllerExists()
        {
            if (Object.FindAnyObjectByType<ScanCaptureUiStyler>() == null)
            {
                var uiObject = new GameObject("ScanCaptureUiStyler");
                uiObject.AddComponent<ScanCaptureUiStyler>();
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

using UnityEngine;
using UnityEngine.SceneManagement;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Finds SkinScanScene UI objects even when the guidance canvas is inactive.
    /// GameObject.Find skips inactive hierarchies, which breaks wiring when the
    /// live-scan mode menu hides ScanGuidanceUI before capture controllers awake.
    /// </summary>
    internal static class ScanSceneUiLookup
    {
        public static GameObject Find(string objectName)
        {
            if (string.IsNullOrWhiteSpace(objectName))
            {
                return null;
            }

            var activeMatch = GameObject.Find(objectName);
            if (activeMatch != null)
            {
                return activeMatch;
            }

            var scene = SceneManager.GetActiveScene();
            if (!scene.isLoaded)
            {
                return null;
            }

            foreach (var root in scene.GetRootGameObjects())
            {
                var match = FindInHierarchy(root.transform, objectName);
                if (match != null)
                {
                    return match;
                }
            }

            return null;
        }

        public static T FindComponent<T>(string objectName) where T : Component
        {
            var target = Find(objectName);
            return target != null ? target.GetComponent<T>() : null;
        }

        private static GameObject FindInHierarchy(Transform parent, string objectName)
        {
            if (parent.name == objectName)
            {
                return parent.gameObject;
            }

            for (var i = 0; i < parent.childCount; i++)
            {
                var match = FindInHierarchy(parent.GetChild(i), objectName);
                if (match != null)
                {
                    return match;
                }
            }

            return null;
        }
    }
}

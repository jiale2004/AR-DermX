using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Controls the device torch for close-range skin capture lighting.
    /// Uses AR Foundation when available and falls back to native iOS torch control.
    /// </summary>
    public sealed class CameraTorchController
    {
        private readonly ARCameraManager m_cameraManager;
        private bool m_isEnabled;

        public CameraTorchController(ARCameraManager cameraManager)
        {
            m_cameraManager = cameraManager;
        }

        public bool IsEnabled => m_isEnabled;

        public bool SetEnabled(bool enabled)
        {
            var arApplied = ApplyArFoundationTorch(enabled);
            var nativeApplied = NativeCaptureBridge.SetDeviceTorch(enabled);

            if (!arApplied && !nativeApplied)
            {
                Debug.LogWarning("[CameraTorchController] Torch could not be enabled on this device/session.");
                m_isEnabled = false;
                return false;
            }

            m_isEnabled = enabled;
            return true;
        }

        public bool Toggle()
        {
            return SetEnabled(!m_isEnabled);
        }

        private bool ApplyArFoundationTorch(bool enabled)
        {
            if (m_cameraManager == null)
            {
                return false;
            }

            if (enabled && !m_cameraManager.DoesCurrentCameraSupportTorch())
            {
                return false;
            }

            var mode = enabled ? XRCameraTorchMode.On : XRCameraTorchMode.Off;
            m_cameraManager.requestedCameraTorchMode = mode;

            var cameraSubsystem = m_cameraManager.subsystem;
            if (cameraSubsystem != null)
            {
                cameraSubsystem.requestedCameraTorchMode = mode;
            }

            return true;
        }
    }
}

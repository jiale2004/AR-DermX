using System;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Host configuration passed from Swift before live/static scan UI is shown.
    /// </summary>
    [Serializable]
    public sealed class LiveScanNetworkConfig
    {
        public string apiBaseUrl = "http://localhost:8000/api/v1";
        public string bearerToken = string.Empty;

        public bool HasBearerToken => !string.IsNullOrWhiteSpace(bearerToken);
    }
}

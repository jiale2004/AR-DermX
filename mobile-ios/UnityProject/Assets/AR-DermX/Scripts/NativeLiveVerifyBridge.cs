using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Routes live verify HTTP through native iOS URLSession to avoid UnityWebRequest stalls.
    /// </summary>
    public static class NativeLiveVerifyBridge
    {
        [Serializable]
        private sealed class NativeVerifyResponsePayload
        {
            public int requestId;
            public bool ok;
            public string body;
            public string error;
        }

        private sealed class PendingResult
        {
            public bool Completed;
            public bool Success;
            public string Body = string.Empty;
            public string Error = string.Empty;
        }

#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")]
        private static extern void ARDermXRequestLiveVerify(
            string url,
            string filename,
            byte[] data,
            int length,
            int requestId);

        [DllImport("__Internal")]
        private static extern void ARDermXRequestLiveSessionSave(
            string url,
            string jsonBody,
            string bearerToken,
            int requestId);
#endif

        private static readonly Dictionary<int, PendingResult> s_pending = new Dictionary<int, PendingResult>();
        private static int s_nextRequestId = 1;

        public static bool IsSupported =>
#if UNITY_IOS && !UNITY_EDITOR
            true;
#else
            false;
#endif

        public static int BeginRequest()
        {
            var requestId = s_nextRequestId++;
            s_pending[requestId] = new PendingResult();
            return requestId;
        }

        public static void PostSessionSave(
            string url,
            string jsonBody,
            string bearerToken,
            int requestId)
        {
#if UNITY_IOS && !UNITY_EDITOR
            if (string.IsNullOrWhiteSpace(jsonBody))
            {
                CompleteRequest(requestId, false, string.Empty, "Live session save payload was empty.");
                return;
            }

            Debug.Log($"[NativeLiveVerifyBridge] POST {url} (save) requestId={requestId}");
            ARDermXRequestLiveSessionSave(
                url,
                jsonBody,
                bearerToken ?? string.Empty,
                requestId);
#else
            CompleteRequest(requestId, false, string.Empty, "Native live session save is unavailable in this build.");
#endif
        }

        public static void PostVerify(string url, string filename, byte[] jpegBytes, int requestId)
        {
#if UNITY_IOS && !UNITY_EDITOR
            if (jpegBytes == null || jpegBytes.Length == 0)
            {
                CompleteRequest(requestId, false, string.Empty, "Live frame JPEG was empty.");
                return;
            }

            Debug.Log($"[NativeLiveVerifyBridge] POST {url} ({jpegBytes.Length} bytes) requestId={requestId}");
            ARDermXRequestLiveVerify(url, filename, jpegBytes, jpegBytes.Length, requestId);
#else
            CompleteRequest(requestId, false, string.Empty, "Native live verify is unavailable in this build.");
#endif
        }

        public static bool TryTakeResult(
            int requestId,
            out bool success,
            out string body,
            out string error)
        {
            success = false;
            body = string.Empty;
            error = string.Empty;

            if (!s_pending.TryGetValue(requestId, out var pending) || !pending.Completed)
            {
                return false;
            }

            success = pending.Success;
            body = pending.Body ?? string.Empty;
            error = pending.Error ?? string.Empty;
            s_pending.Remove(requestId);
            return true;
        }

        public static void CancelRequest(int requestId)
        {
            if (s_pending.TryGetValue(requestId, out var pending))
            {
                pending.Completed = true;
                pending.Success = false;
                pending.Error = "Request cancelled.";
            }
        }

        public static void HandleResponse(string json)
        {
            if (string.IsNullOrWhiteSpace(json))
            {
                Debug.LogWarning("[NativeLiveVerifyBridge] Empty native verify response.");
                return;
            }

            NativeVerifyResponsePayload payload;
            try
            {
                payload = JsonUtility.FromJson<NativeVerifyResponsePayload>(json);
            }
            catch (Exception exception)
            {
                Debug.LogWarning($"[NativeLiveVerifyBridge] Invalid response JSON: {exception.Message}");
                return;
            }

            if (payload == null)
            {
                return;
            }

            if (payload.ok)
            {
                CompleteRequest(payload.requestId, true, payload.body ?? string.Empty, string.Empty);
                return;
            }

            CompleteRequest(
                payload.requestId,
                false,
                string.Empty,
                string.IsNullOrWhiteSpace(payload.error) ? "Native verify failed." : payload.error);
        }

        private static void CompleteRequest(int requestId, bool success, string body, string error)
        {
            if (!s_pending.TryGetValue(requestId, out var pending))
            {
                return;
            }

            pending.Completed = true;
            pending.Success = success;
            pending.Body = body;
            pending.Error = error;
        }
    }
}

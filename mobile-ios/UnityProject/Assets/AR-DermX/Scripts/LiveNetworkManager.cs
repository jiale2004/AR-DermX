using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Sends live AR frames to FastAPI and maintains in-memory session results.
    /// Uses raw model inference only (no body_part field) to demonstrate classifier confidence.
    /// </summary>
    public sealed class LiveNetworkManager : MonoBehaviour
    {
        [SerializeField] private string m_apiBaseUrl = "http://localhost:8000/api/v1";
        [SerializeField] private string m_verifyPath = "scans/verify-raw";
        [SerializeField] private string m_savePath = "scans/live-session";
        [SerializeField] private float m_requestTimeoutSeconds = 30f;
        private const string LiveScanPollHeaderName = "X-Live-Scan-Poll";
        [SerializeField] private string m_bearerToken = string.Empty;

        private readonly List<LiveScanResult> m_sessionResults = new List<LiveScanResult>();

        public IReadOnlyList<LiveScanResult> SessionResults => m_sessionResults;
        public float RequestTimeoutSeconds => Mathf.Max(1f, m_requestTimeoutSeconds);

        public event Action<LiveScanResult> ResultReceived;
        public event Action<string> RequestFailed;
        public event Action<string> SessionSaved;
        public event Action<string> SessionSaveFailed;

        public void Configure(string apiBaseUrl, string bearerToken)
        {
            if (!string.IsNullOrWhiteSpace(apiBaseUrl))
            {
                m_apiBaseUrl = apiBaseUrl.TrimEnd('/');
            }

            m_bearerToken = bearerToken ?? string.Empty;
        }

        public void ClearSession()
        {
            m_sessionResults.Clear();
        }

        public LiveScanResult GetBestSessionResult()
        {
            if (m_sessionResults.Count == 0)
            {
                return null;
            }

            return m_sessionResults
                .OrderByDescending(result => result.ConfidencePercent)
                .ThenByDescending(result => result.CapturedAtUtc)
                .First();
        }

        public IEnumerator PostVerifyFrameCoroutine(byte[] jpegBytes, Action<LiveScanResult> onSuccess, Action<string> onError)
        {
            if (jpegBytes == null || jpegBytes.Length == 0)
            {
                onError?.Invoke("Live frame JPEG was empty.");
                yield break;
            }

            var verifyUrl = BuildUrl(m_verifyPath);
            var filename = $"live-{DateTime.UtcNow:yyyyMMdd-HHmmss-fff}.jpg";

            if (NativeLiveVerifyBridge.IsSupported)
            {
                yield return PostVerifyViaNativeBridgeCoroutine(
                    verifyUrl,
                    filename,
                    jpegBytes,
                    onSuccess,
                    onError);
                yield break;
            }

            Debug.Log($"[LiveNetworkManager] POST {verifyUrl} ({jpegBytes.Length} bytes)");

            using var request = new UnityWebRequest(verifyUrl, UnityWebRequest.kHttpVerbPOST);
            request.uploadHandler = new UploadHandlerRaw(jpegBytes);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.chunkedTransfer = false;
            request.SetRequestHeader("Content-Type", "image/jpeg");
            request.SetRequestHeader("Accept", "application/json");
            request.SetRequestHeader(LiveScanPollHeaderName, "1");
            request.SetRequestHeader("X-Upload-Filename", filename);
            request.SetRequestHeader("Expect", string.Empty);
            request.SetRequestHeader("Connection", "close");
            request.timeout = Mathf.CeilToInt(m_requestTimeoutSeconds);

            var asyncOp = request.SendWebRequest();
            var timeoutSeconds = Mathf.Max(1f, m_requestTimeoutSeconds);
            var startedAtRealtime = Time.realtimeSinceStartup;
            var forcedTimeout = false;

            while (!asyncOp.isDone)
            {
                if (Time.realtimeSinceStartup - startedAtRealtime >= timeoutSeconds)
                {
                    forcedTimeout = true;
                    Debug.LogWarning(
                        $"[LiveNetworkManager] Verify watchdog timeout after {timeoutSeconds:F1}s. Aborting request.");
                    request.Abort();
                    break;
                }

                yield return null;
            }

            if (forcedTimeout && request.result == UnityWebRequest.Result.InProgress)
            {
                // Give Unity one frame to finalize result/error after Abort().
                yield return null;
            }

            Debug.Log(
                $"[LiveNetworkManager] Verify HTTP {(long)request.responseCode} " +
                $"result={request.result} error={request.error}");

            if (request.result != UnityWebRequest.Result.Success)
            {
                var detail = forcedTimeout
                    ? $"Client timeout after {timeoutSeconds:F1}s"
                    : string.IsNullOrWhiteSpace(request.error)
                    ? $"HTTP {(long)request.responseCode}"
                    : request.error;
                var body = request.downloadHandler?.text;
                if (!string.IsNullOrWhiteSpace(body))
                {
                    detail = $"{detail}: {body}";
                }

                Debug.LogWarning($"[LiveNetworkManager] Verify request failed: {detail}");
                RequestFailed?.Invoke(detail);
                onError?.Invoke(detail);
                yield break;
            }

            var responseJson = request.downloadHandler.text;
            if (!LiveVerifyResponseParser.TryParse(
                    responseJson,
                    out var predictedLabel,
                    out var confidencePercent,
                    out var topPredictions,
                    out var detections))
            {
                const string parseError = "Unable to parse verify response JSON.";
                Debug.LogWarning($"[LiveNetworkManager] {parseError} Body: {responseJson}");
                RequestFailed?.Invoke(parseError);
                onError?.Invoke(parseError);
                yield break;
            }

            Debug.Log(
                $"[LiveNetworkManager] Live result: {predictedLabel} ({confidencePercent:F1}%). " +
                $"Body: {responseJson}");

            var result = new LiveScanResult(
                predictedLabel,
                confidencePercent,
                DateTime.UtcNow,
                topPredictions,
                detections);
            m_sessionResults.Add(result);
            ResultReceived?.Invoke(result);
            onSuccess?.Invoke(result);
        }

        private IEnumerator PostVerifyViaNativeBridgeCoroutine(
            string verifyUrl,
            string filename,
            byte[] jpegBytes,
            Action<LiveScanResult> onSuccess,
            Action<string> onError)
        {
            var requestId = NativeLiveVerifyBridge.BeginRequest();
            NativeLiveVerifyBridge.PostVerify(verifyUrl, filename, jpegBytes, requestId);

            var timeoutSeconds = Mathf.Max(1f, m_requestTimeoutSeconds);
            var startedAtRealtime = Time.realtimeSinceStartup;
            var success = false;
            var responseJson = string.Empty;
            var nativeError = string.Empty;

            while (!NativeLiveVerifyBridge.TryTakeResult(
                       requestId,
                       out success,
                       out responseJson,
                       out nativeError))
            {
                if (Time.realtimeSinceStartup - startedAtRealtime >= timeoutSeconds)
                {
                    NativeLiveVerifyBridge.CancelRequest(requestId);
                    var timeoutDetail = $"Client timeout after {timeoutSeconds:F1}s";
                    Debug.LogWarning($"[LiveNetworkManager] Native verify timeout: {timeoutDetail}");
                    RequestFailed?.Invoke(timeoutDetail);
                    onError?.Invoke(timeoutDetail);
                    yield break;
                }

                yield return null;
            }

            if (!success)
            {
                var detail = string.IsNullOrWhiteSpace(nativeError) ? "Native verify failed." : nativeError;
                Debug.LogWarning($"[LiveNetworkManager] Native verify failed: {detail}");
                RequestFailed?.Invoke(detail);
                onError?.Invoke(detail);
                yield break;
            }

            Debug.Log($"[LiveNetworkManager] Native verify HTTP 200 result=Success");

            if (!LiveVerifyResponseParser.TryParse(
                    responseJson,
                    out var predictedLabel,
                    out var confidencePercent,
                    out var topPredictions,
                    out var detections))
            {
                const string parseError = "Unable to parse verify response JSON.";
                Debug.LogWarning($"[LiveNetworkManager] {parseError} Body: {responseJson}");
                RequestFailed?.Invoke(parseError);
                onError?.Invoke(parseError);
                yield break;
            }

            Debug.Log(
                $"[LiveNetworkManager] Live result: {predictedLabel} ({confidencePercent:F1}%). " +
                $"Body: {responseJson}");

            var result = new LiveScanResult(
                predictedLabel,
                confidencePercent,
                DateTime.UtcNow,
                topPredictions,
                detections);
            m_sessionResults.Add(result);
            ResultReceived?.Invoke(result);
            onSuccess?.Invoke(result);
        }

        public IEnumerator SaveBestSessionResultCoroutine(Action onComplete)
        {
            var best = GetBestSessionResult();
            if (best == null)
            {
                SessionSaveFailed?.Invoke("No live scan results to save.");
                onComplete?.Invoke();
                yield break;
            }

            var saveUrl = BuildUrl(m_savePath);
            var payload = BuildSavePayload(best, m_sessionResults.Count);

            if (NativeLiveVerifyBridge.IsSupported)
            {
                yield return SaveViaNativeBridgeCoroutine(saveUrl, payload, onComplete);
                yield break;
            }

            yield return SaveViaUnityWebRequestCoroutine(saveUrl, payload, onComplete);
        }

        private IEnumerator SaveViaNativeBridgeCoroutine(string saveUrl, string payload, Action onComplete)
        {
            var requestId = NativeLiveVerifyBridge.BeginRequest();
            NativeLiveVerifyBridge.PostSessionSave(saveUrl, payload, m_bearerToken, requestId);

            var timeoutSeconds = Mathf.Max(1f, m_requestTimeoutSeconds);
            var startedAtRealtime = Time.realtimeSinceStartup;
            var success = false;
            var responseBody = string.Empty;
            var nativeError = string.Empty;

            while (!NativeLiveVerifyBridge.TryTakeResult(
                       requestId,
                       out success,
                       out responseBody,
                       out nativeError))
            {
                if (Time.realtimeSinceStartup - startedAtRealtime >= timeoutSeconds)
                {
                    NativeLiveVerifyBridge.CancelRequest(requestId);
                    var timeoutDetail = $"Client timeout after {timeoutSeconds:F1}s";
                    Debug.LogWarning($"[LiveNetworkManager] Native save timeout: {timeoutDetail}");
                    SessionSaveFailed?.Invoke(timeoutDetail);
                    onComplete?.Invoke();
                    yield break;
                }

                yield return null;
            }

            if (!success)
            {
                var detail = string.IsNullOrWhiteSpace(nativeError) ? "Native save failed." : nativeError;
                Debug.LogWarning($"[LiveNetworkManager] Native save failed: {detail}");
                SessionSaveFailed?.Invoke(detail);
                onComplete?.Invoke();
                yield break;
            }

            HandleSaveResponseBody(responseBody, onComplete);
        }

        private IEnumerator SaveViaUnityWebRequestCoroutine(string saveUrl, string payload, Action onComplete)
        {
            var bodyRaw = Encoding.UTF8.GetBytes(payload);

            using var request = new UnityWebRequest(saveUrl, UnityWebRequest.kHttpVerbPOST);
            request.uploadHandler = new UploadHandlerRaw(bodyRaw);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");
            request.SetRequestHeader("Accept", "application/json");
            request.timeout = Mathf.CeilToInt(m_requestTimeoutSeconds);
            ApplyAuthHeader(request);

            var asyncOp = request.SendWebRequest();
            var timeoutSeconds = Mathf.Max(1f, m_requestTimeoutSeconds);
            var startedAtRealtime = Time.realtimeSinceStartup;
            var forcedTimeout = false;

            while (!asyncOp.isDone)
            {
                if (Time.realtimeSinceStartup - startedAtRealtime >= timeoutSeconds)
                {
                    forcedTimeout = true;
                    Debug.LogWarning(
                        $"[LiveNetworkManager] Save watchdog timeout after {timeoutSeconds:F1}s. Aborting request.");
                    request.Abort();
                    break;
                }

                yield return null;
            }

            if (forcedTimeout && request.result == UnityWebRequest.Result.InProgress)
            {
                yield return null;
            }

            if (request.result != UnityWebRequest.Result.Success)
            {
                var detail = forcedTimeout
                    ? $"Client timeout after {timeoutSeconds:F1}s"
                    : string.IsNullOrWhiteSpace(request.error)
                    ? $"HTTP {(long)request.responseCode}"
                    : request.error;
                var body = request.downloadHandler?.text;
                if (!string.IsNullOrWhiteSpace(body))
                {
                    detail = $"{detail}: {body}";
                }

                SessionSaveFailed?.Invoke(detail);
                onComplete?.Invoke();
                yield break;
            }

            HandleSaveResponseBody(request.downloadHandler.text, onComplete);
        }

        private void HandleSaveResponseBody(string responseBody, Action onComplete)
        {
            if (LiveVerifyResponseParser.TryParseSaveResponse(
                    responseBody,
                    out var saved,
                    out var detailMessage,
                    out _))
            {
                if (saved)
                {
                    SessionSaved?.Invoke(string.IsNullOrWhiteSpace(detailMessage)
                        ? "Live session saved."
                        : detailMessage);
                }
                else
                {
                    SessionSaveFailed?.Invoke(string.IsNullOrWhiteSpace(detailMessage)
                        ? "Live session was not saved."
                        : detailMessage);
                }
            }
            else
            {
                SessionSaved?.Invoke("Live session saved.");
            }

            onComplete?.Invoke();
        }

        private string BuildUrl(string path)
        {
            var trimmedPath = path.TrimStart('/');
            return $"{m_apiBaseUrl.TrimEnd('/')}/{trimmedPath}";
        }

        private void ApplyAuthHeader(UnityWebRequest request)
        {
            if (string.IsNullOrWhiteSpace(m_bearerToken))
            {
                return;
            }

            request.SetRequestHeader("Authorization", $"Bearer {m_bearerToken}");
        }

        private static string BuildSavePayload(LiveScanResult best, int sessionFrameCount)
        {
            var escapedLabel = best.PredictedClass.Replace("\\", "\\\\").Replace("\"", "\\\"");
            return "{"
                   + "\"predicted_label\":\"" + escapedLabel + "\","
                   + "\"confidence_percent\":" + best.ConfidencePercent.ToString("F3", System.Globalization.CultureInfo.InvariantCulture) + ","
                   + "\"mode\":\"live_ar\","
                   + "\"session_frame_count\":" + sessionFrameCount
                   + "}";
        }

    }
}

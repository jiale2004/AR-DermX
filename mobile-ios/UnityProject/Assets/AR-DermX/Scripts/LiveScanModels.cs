using System;
using System.Globalization;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// One inference result captured during a live AR session.
    /// Maps to a single POST /api/v1/scans/verify response (no body_part — raw model only).
    /// </summary>
    [Serializable]
    public sealed class LiveScanResult
    {
        public LiveScanResult(string predictedClass, float confidencePercent, DateTime capturedAtUtc)
        {
            PredictedClass = predictedClass ?? string.Empty;
            ConfidencePercent = confidencePercent;
            CapturedAtUtc = capturedAtUtc;
        }

        /// <summary>Top predicted disease label from the backend.</summary>
        public string PredictedClass { get; }

        /// <summary>Model confidence on a 0–100 scale.</summary>
        public float ConfidencePercent { get; }

        public DateTime CapturedAtUtc { get; }

        public override string ToString()
        {
            return $"{PredictedClass}: {ConfidencePercent:F1}%";
        }
    }

    /// <summary>
    /// Parses FastAPI <c>ScanVerifyResponse</c> JSON without Newtonsoft.
    /// Supports snake_case keys and the <c>confidence (%)</c> alias.
    /// </summary>
    public static class LiveVerifyResponseParser
    {
        public static bool TryParse(string json, out string predictedLabel, out float confidencePercent)
        {
            predictedLabel = string.Empty;
            confidencePercent = 0f;

            if (string.IsNullOrWhiteSpace(json))
            {
                return false;
            }

            if (!TryReadString(json, "predicted_label", out predictedLabel))
            {
                return false;
            }

            if (TryReadNumber(json, "confidence (%)", out confidencePercent))
            {
                return true;
            }

            return TryReadNumber(json, "confidence", out confidencePercent);
        }

        private static bool TryReadString(string json, string key, out string value)
        {
            value = string.Empty;
            var token = $"\"{key}\":";
            var index = json.IndexOf(token, StringComparison.Ordinal);
            if (index < 0)
            {
                return false;
            }

            index += token.Length;
            while (index < json.Length && char.IsWhiteSpace(json[index]))
            {
                index++;
            }

            if (index >= json.Length || json[index] != '"')
            {
                return false;
            }

            index++;
            var end = json.IndexOf('"', index);
            if (end < 0)
            {
                return false;
            }

            value = json.Substring(index, end - index);
            return !string.IsNullOrWhiteSpace(value);
        }

        private static bool TryReadNumber(string json, string key, out float value)
        {
            value = 0f;
            var token = $"\"{key}\":";
            var index = json.IndexOf(token, StringComparison.Ordinal);
            if (index < 0)
            {
                return false;
            }

            index += token.Length;
            while (index < json.Length && char.IsWhiteSpace(json[index]))
            {
                index++;
            }

            var end = index;
            while (end < json.Length && "0123456789.-".IndexOf(json[end]) >= 0)
            {
                end++;
            }

            if (end <= index)
            {
                return false;
            }

            return float.TryParse(
                json.Substring(index, end - index),
                NumberStyles.Float,
                CultureInfo.InvariantCulture,
                out value);
        }
    }
}

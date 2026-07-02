using System;
using System.Globalization;
using System.Text.RegularExpressions;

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
        private static readonly RegexOptions s_regexOptions = RegexOptions.CultureInvariant;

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
                TryReadString(json, "raw_predicted_label", out predictedLabel);
            }

            if (string.IsNullOrWhiteSpace(predictedLabel))
            {
                return false;
            }

            if (TryReadNumber(json, "raw confidence (%)", out confidencePercent))
            {
                return true;
            }

            if (TryReadNumber(json, "confidence (%)", out confidencePercent))
            {
                return true;
            }

            if (TryReadNumber(json, "confidence_percent", out confidencePercent))
            {
                return true;
            }

            return TryReadNumber(json, "confidence", out confidencePercent);
        }

        private static bool TryReadString(string json, string key, out string value)
        {
            value = string.Empty;
            var match = Regex.Match(
                json,
                BuildStringPattern(key),
                s_regexOptions);
            if (!match.Success || match.Groups.Count < 2)
            {
                return false;
            }

            value = Regex.Unescape(match.Groups[1].Value);
            return !string.IsNullOrWhiteSpace(value);
        }

        private static bool TryReadNumber(string json, string key, out float value)
        {
            value = 0f;
            var match = Regex.Match(
                json,
                BuildNumberPattern(key),
                s_regexOptions);
            if (!match.Success || match.Groups.Count < 2)
            {
                return false;
            }

            return float.TryParse(
                match.Groups[1].Value,
                NumberStyles.Float,
                CultureInfo.InvariantCulture,
                out value);
        }

        private static string BuildStringPattern(string key)
        {
            return "\\\"" + Regex.Escape(key) + "\\\"\\s*:\\s*\\\"((?:\\\\.|[^\\\"\\\\])*)\\\"";
        }

        private static string BuildNumberPattern(string key)
        {
            return "\\\"" + Regex.Escape(key) + "\\\"\\s*:\\s*([-+]?\\d*\\.?\\d+(?:[eE][-+]?\\d+)?)";
        }
        public static bool TryParseSaveResponse(string json, out bool saved, out string detail, out int? scanId)
        {
            saved = false;
            detail = string.Empty;
            scanId = null;

            if (string.IsNullOrWhiteSpace(json))
            {
                return false;
            }

            if (!TryReadBool(json, "saved", out saved))
            {
                return false;
            }

            TryReadString(json, "detail", out detail);
            if (TryReadInt(json, "scan_id", out var parsedScanId))
            {
                scanId = parsedScanId;
            }

            return true;
        }

        private static bool TryReadBool(string json, string key, out bool value)
        {
            value = false;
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

            if (index >= json.Length)
            {
                return false;
            }

            if (json.AsSpan(index).StartsWith("true".AsSpan(), StringComparison.Ordinal))
            {
                value = true;
                return true;
            }

            if (json.AsSpan(index).StartsWith("false".AsSpan(), StringComparison.Ordinal))
            {
                value = false;
                return true;
            }

            return false;
        }

        private static bool TryReadInt(string json, string key, out int value)
        {
            value = 0;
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
            while (end < json.Length && "0123456789".IndexOf(json[end]) >= 0)
            {
                end++;
            }

            if (end <= index)
            {
                return false;
            }

            return int.TryParse(
                json.Substring(index, end - index),
                NumberStyles.Integer,
                CultureInfo.InvariantCulture,
                out value);
        }
    }
}

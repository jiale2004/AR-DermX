using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// One ranked disease hypothesis from a verify response.
    /// </summary>
    [Serializable]
    public sealed class LivePredictionItem
    {
        public LivePredictionItem(string label, float confidencePercent)
        {
            Label = label ?? string.Empty;
            ConfidencePercent = confidencePercent;
        }

        public string Label { get; }

        /// <summary>Model confidence on a 0–100 scale.</summary>
        public float ConfidencePercent { get; }

        public float ConfidenceFraction =>
            Math.Max(0f, Math.Min(1f, ConfidencePercent / 100f));
    }

    /// <summary>
    /// One YOLO detection box returned during live AR polling.
    /// Coordinates are normalized to the analysed 224×224 frame (YOLO top-left origin).
    /// </summary>
    [Serializable]
    public sealed class LiveDetectionItem
    {
        public LiveDetectionItem(
            string label,
            float confidencePercent,
            float xCenter,
            float yCenter,
            float width,
            float height)
        {
            Label = label ?? string.Empty;
            ConfidencePercent = confidencePercent;
            XCenter = xCenter;
            YCenter = yCenter;
            Width = width;
            Height = height;
        }

        public string Label { get; }

        public float ConfidencePercent { get; }

        public float XCenter { get; }

        public float YCenter { get; }

        public float Width { get; }

        public float Height { get; }

        public float ConfidenceFraction =>
            Math.Max(0f, Math.Min(1f, ConfidencePercent / 100f));

        public bool HasValidBox => Width > 0f && Height > 0f;

        /// <summary>
        /// Shrinks oversized pseudo-label boxes so live AR overlays stay localized.
        /// </summary>
        public LiveDetectionItem ClampedForDisplay(
            float maxSideFraction = 0.65f,
            float maxAreaFraction = 0.42f)
        {
            if (!HasValidBox)
            {
                return this;
            }

            var width = Math.Min(Width, maxSideFraction);
            var height = Math.Min(Height, maxSideFraction);
            var area = width * height;
            if (area > maxAreaFraction && maxAreaFraction > 0f)
            {
                var scale = (float)Math.Sqrt(maxAreaFraction / area);
                width *= scale;
                height *= scale;
            }

            var halfWidth = width * 0.5f;
            var halfHeight = height * 0.5f;
            var xCenter = Math.Max(halfWidth, Math.Min(1f - halfWidth, XCenter));
            var yCenter = Math.Max(halfHeight, Math.Min(1f - halfHeight, YCenter));
            return new LiveDetectionItem(
                Label,
                ConfidencePercent,
                xCenter,
                yCenter,
                width,
                height);
        }
    }

    /// <summary>
    /// One inference result captured during a live AR session.
    /// Maps to a single POST /api/v1/scans/verify response (no body_part — raw model only).
    /// </summary>
    [Serializable]
    public sealed class LiveScanResult
    {
        private static readonly LivePredictionItem[] s_emptyPredictions = Array.Empty<LivePredictionItem>();
        private static readonly LiveDetectionItem[] s_emptyDetections = Array.Empty<LiveDetectionItem>();

        public LiveScanResult(
            string predictedClass,
            float confidencePercent,
            DateTime capturedAtUtc,
            IReadOnlyList<LivePredictionItem> topPredictions = null,
            IReadOnlyList<LiveDetectionItem> detections = null)
        {
            PredictedClass = predictedClass ?? string.Empty;
            ConfidencePercent = confidencePercent;
            CapturedAtUtc = capturedAtUtc;
            TopPredictions = topPredictions == null || topPredictions.Count == 0
                ? s_emptyPredictions
                : topPredictions;
            Detections = detections == null || detections.Count == 0
                ? s_emptyDetections
                : detections;
        }

        /// <summary>Top predicted disease label from the backend.</summary>
        public string PredictedClass { get; }

        /// <summary>Model confidence on a 0–100 scale.</summary>
        public float ConfidencePercent { get; }

        public DateTime CapturedAtUtc { get; }

        /// <summary>Top disease hypothesis returned by the backend (single item for live AR).</summary>
        public IReadOnlyList<LivePredictionItem> TopPredictions { get; }

    /// <summary>YOLO box on the analysed frame; label/confidence are EfficientNet on the crop.</summary>
    public IReadOnlyList<LiveDetectionItem> Detections { get; }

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
            return TryParse(json, out predictedLabel, out confidencePercent, out _, out _);
        }

        public static bool TryParse(
            string json,
            out string predictedLabel,
            out float confidencePercent,
            out List<LivePredictionItem> topPredictions)
        {
            return TryParse(json, out predictedLabel, out confidencePercent, out topPredictions, out _);
        }

        public static bool TryParse(
            string json,
            out string predictedLabel,
            out float confidencePercent,
            out List<LivePredictionItem> topPredictions,
            out List<LiveDetectionItem> detections)
        {
            predictedLabel = string.Empty;
            confidencePercent = 0f;
            topPredictions = new List<LivePredictionItem>();
            detections = new List<LiveDetectionItem>();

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

            var parsedConfidence = false;
            if (TryReadNumber(json, "raw confidence (%)", out confidencePercent))
            {
                parsedConfidence = true;
            }
            else if (TryReadNumber(json, "confidence (%)", out confidencePercent))
            {
                parsedConfidence = true;
            }
            else if (TryReadNumber(json, "confidence_percent", out confidencePercent))
            {
                parsedConfidence = true;
            }
            else
            {
                parsedConfidence = TryReadNumber(json, "confidence", out confidencePercent);
            }

            TryParseTopPredictions(json, topPredictions);
            TryParseDetections(json, detections);
            return parsedConfidence;
        }

        public static bool TryParseDetections(string json, List<LiveDetectionItem> detections)
        {
            detections.Clear();
            if (string.IsNullOrWhiteSpace(json))
            {
                return false;
            }

            var arrayToken = "\"detections\"";
            var arrayStart = json.IndexOf(arrayToken, StringComparison.Ordinal);
            if (arrayStart < 0)
            {
                return false;
            }

            var bracketStart = json.IndexOf('[', arrayStart);
            if (bracketStart < 0)
            {
                return false;
            }

            var bracketEnd = FindMatchingBracket(json, bracketStart);
            if (bracketEnd <= bracketStart)
            {
                return false;
            }

            var arrayBody = json.Substring(bracketStart + 1, bracketEnd - bracketStart - 1);
            var objectPattern = new Regex("\\{[^{}]*\\}", s_regexOptions);
            foreach (Match objectMatch in objectPattern.Matches(arrayBody))
            {
                var itemJson = objectMatch.Value;
                if (!TryReadString(itemJson, "label", out var label))
                {
                    continue;
                }

                if (!TryReadNumber(itemJson, "confidence (%)", out var confidence)
                    && !TryReadNumber(itemJson, "confidence", out confidence))
                {
                    continue;
                }

                if (!TryReadNumber(itemJson, "x_center", out var xCenter)
                    || !TryReadNumber(itemJson, "y_center", out var yCenter)
                    || !TryReadNumber(itemJson, "width", out var width)
                    || !TryReadNumber(itemJson, "height", out var height))
                {
                    continue;
                }

                if (string.IsNullOrWhiteSpace(label) || width <= 0f || height <= 0f)
                {
                    continue;
                }

                detections.Add(new LiveDetectionItem(label, confidence, xCenter, yCenter, width, height));
            }

            return detections.Count > 0;
        }

        public static bool TryParseTopPredictions(string json, List<LivePredictionItem> predictions)
        {
            predictions.Clear();
            if (string.IsNullOrWhiteSpace(json))
            {
                return false;
            }

            var arrayToken = "\"top_predictions\"";
            var arrayStart = json.IndexOf(arrayToken, StringComparison.Ordinal);
            if (arrayStart < 0)
            {
                return false;
            }

            var bracketStart = json.IndexOf('[', arrayStart);
            if (bracketStart < 0)
            {
                return false;
            }

            var bracketEnd = FindMatchingBracket(json, bracketStart);
            if (bracketEnd <= bracketStart)
            {
                return false;
            }

            var arrayBody = json.Substring(bracketStart + 1, bracketEnd - bracketStart - 1);
            var itemPattern = new Regex(
                "\"label\"\\s*:\\s*\"((?:\\\\.|[^\"\\\\])*)\"\\s*,\\s*\"confidence \\(%\\)\"\\s*:\\s*([-+]?\\d*\\.?\\d+(?:[eE][-+]?\\d+)?)",
                s_regexOptions);

            foreach (Match match in itemPattern.Matches(arrayBody))
            {
                if (!match.Success || match.Groups.Count < 3)
                {
                    continue;
                }

                var label = Regex.Unescape(match.Groups[1].Value);
                if (!float.TryParse(
                        match.Groups[2].Value,
                        NumberStyles.Float,
                        CultureInfo.InvariantCulture,
                        out var confidence))
                {
                    continue;
                }

                if (!string.IsNullOrWhiteSpace(label))
                {
                    predictions.Add(new LivePredictionItem(label, confidence));
                }
            }

            return predictions.Count > 0;
        }

        private static int FindMatchingBracket(string json, int openIndex)
        {
            var depth = 0;
            for (var i = openIndex; i < json.Length; i++)
            {
                if (json[i] == '[')
                {
                    depth++;
                }
                else if (json[i] == ']')
                {
                    depth--;
                    if (depth == 0)
                    {
                        return i;
                    }
                }
            }

            return -1;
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

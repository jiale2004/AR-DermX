using System;
using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;

namespace ARDermX.UnityBridge
{
    /// <summary>
    /// Estimates camera-to-skin distance using environment depth when available,
    /// with a throttled AR raycast fallback at the frame center.
    /// </summary>
    public sealed class SkinDistanceEstimator
    {
        private const float MinPlausibleDistanceCm = 3f;
        private const float MaxPlausibleDistanceCm = 80f;
        private const float SampleIntervalSeconds = 0.25f;

        private static readonly TrackableType s_raycastTypes =
            TrackableType.FeaturePoint | TrackableType.PlaneWithinPolygon;

        private readonly ARRaycastManager m_raycastManager;
        private readonly AROcclusionManager m_occlusionManager;
        private readonly Camera m_arCamera;
        private readonly ArScreenCoordinateMapper m_coordinateMapper;
        private readonly List<ARRaycastHit> m_hits = new List<ARRaycastHit>(8);

        private float m_nextSampleTime;
        private float m_cachedDistanceCm;
        private bool m_hasCachedDistance;

        public SkinDistanceEstimator(
            ARRaycastManager raycastManager,
            AROcclusionManager occlusionManager,
            Camera arCamera)
        {
            m_raycastManager = raycastManager;
            m_occlusionManager = occlusionManager;
            m_arCamera = arCamera;
            m_coordinateMapper = new ArScreenCoordinateMapper(arCamera);
        }

        public bool TryGetDistanceCm(Vector2 uiScreenPoint, out float distanceCm)
        {
            if (Time.unscaledTime < m_nextSampleTime)
            {
                if (m_hasCachedDistance)
                {
                    distanceCm = m_cachedDistanceCm;
                    return true;
                }

                distanceCm = 0f;
                return false;
            }

            m_nextSampleTime = Time.unscaledTime + SampleIntervalSeconds;
            var raycastPoint = m_coordinateMapper.ToRaycastPoint(uiScreenPoint);

            if (TrySampleEnvironmentDepthCm(raycastPoint, out distanceCm) ||
                TrySampleRaycastCm(raycastPoint, out distanceCm))
            {
                m_cachedDistanceCm = distanceCm;
                m_hasCachedDistance = true;
                return true;
            }

            m_hasCachedDistance = false;
            distanceCm = 0f;
            return false;
        }

        public void Reset()
        {
            m_nextSampleTime = 0f;
            m_hasCachedDistance = false;
            m_cachedDistanceCm = 0f;
        }

        private bool TrySampleEnvironmentDepthCm(Vector2 raycastPoint, out float distanceCm)
        {
            distanceCm = 0f;
            if (m_occlusionManager == null || !m_occlusionManager.enabled)
            {
                return false;
            }

            if (!m_occlusionManager.TryAcquireEnvironmentDepthCpuImage(out var depthImage))
            {
                return false;
            }

            using (depthImage)
            {
                if (depthImage.width <= 0 || depthImage.height <= 0 || Screen.width <= 0f || Screen.height <= 0f)
                {
                    return false;
                }

                var x = Mathf.Clamp(
                    Mathf.RoundToInt(raycastPoint.x / Screen.width * depthImage.width),
                    0,
                    depthImage.width - 1);
                var y = Mathf.Clamp(
                    Mathf.RoundToInt(raycastPoint.y / Screen.height * depthImage.height),
                    0,
                    depthImage.height - 1);

                var conversionParams = new XRCpuImage.ConversionParams
                {
                    inputRect = new RectInt(x, y, 1, 1),
                    outputDimensions = new Vector2Int(1, 1),
                    outputFormat = TextureFormat.RFloat,
                    transformation = XRCpuImage.Transformation.None
                };

                var bufferSize = depthImage.GetConvertedDataSize(conversionParams);
                var buffer = new NativeArray<byte>(bufferSize, Allocator.Temp);
                try
                {
                    depthImage.Convert(conversionParams, buffer);
                    var depthMeters = buffer.Reinterpret<float>(1)[0];
                    if (float.IsNaN(depthMeters) || depthMeters <= 0f)
                    {
                        return false;
                    }

                    distanceCm = depthMeters * 100f;
                    return IsPlausible(distanceCm);
                }
                catch (InvalidOperationException)
                {
                    return false;
                }
                catch (ArgumentException)
                {
                    return false;
                }
                finally
                {
                    buffer.Dispose();
                }
            }
        }

        private bool TrySampleRaycastCm(Vector2 raycastPoint, out float distanceCm)
        {
            distanceCm = 0f;
            if (m_raycastManager == null)
            {
                return false;
            }

            m_hits.Clear();
            if (!m_raycastManager.Raycast(raycastPoint, m_hits, s_raycastTypes))
            {
                return false;
            }

            var cameraTransform = m_arCamera != null ? m_arCamera.transform : null;
            foreach (var hit in m_hits)
            {
                var meters = cameraTransform != null
                    ? Vector3.Distance(cameraTransform.position, hit.pose.position)
                    : hit.distance;
                var candidateCm = meters * 100f;
                if (IsPlausible(candidateCm))
                {
                    distanceCm = candidateCm;
                    return true;
                }
            }

            return false;
        }

        private static bool IsPlausible(float distanceCm)
        {
            return distanceCm >= MinPlausibleDistanceCm && distanceCm <= MaxPlausibleDistanceCm;
        }
    }
}

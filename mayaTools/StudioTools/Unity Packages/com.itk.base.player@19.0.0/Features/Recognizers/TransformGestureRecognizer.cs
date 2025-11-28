using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum TransformFeatureDirection
    {
        Upward,
        Downward,
        Inward,
        Outward,
        Forward,
        Backward,
    }

    public enum TransformFeatureType
    {
        Position,
        Rotation,
        Velocity,
    }

    public enum TransformFeatures
    {
        PositionUpward,
        PositionDownward,
        PositionInward,
        PositionOutward,
        PositionForward,
        PositionBackward,
        RotationUpward,
        RotationDownward,
        RotationInward,
        RotationOutward,
        RotationForward,
        RotationBackward,
        VelocityUpward,
        VelocityDownward,
        VelocityInward,
        VelocityOutward,
        VelocityForward,
        VelocityBackward,
    }

    [AddComponentMenu("ITK/Base/Player/TransformGestureRecognizer")]
    [InspectorHelp("",
                   "")]
    public class TransformGestureRecognizer : GestureRecognizer
    {
        public static readonly int TransformFeatureCount = 6*3;

        public Transform FeatureTransform;
        public Chirality FeatureChirality; // reverses inward/outward
        public Vector3 FeatureForwardAxis = Vector3.forward;
        public Transform ReferenceTransform;
        public Pose ReferenceOffset = Pose.identity; // offset relative to the Space for the origin

        public float PositionScale = 1f;
        public float RotationScale = 1f;
        public float VelocityScale = 1f;
        public float VelocityFiltering = 0.9f;

        [Group(InspectorGroups.Debugging)]
        public TransformFeatures DebugFeature = TransformFeatures.PositionForward;

        public override string GetFeatureName(int index) => ((TransformFeatures)index).ToString();

        public float GetValue(TransformFeatures feature) => FeatureVector[(int)feature];

        public float GetValueClamped(TransformFeatures feature) => Mathf.Clamp01(FeatureVector[(int)feature]);

        public override void EnsureFeatureVector()
        {
            if (FeatureVector == null || FeatureVector.Count != TransformFeatureCount)
            {
                FeatureVector = new List<float>(TransformFeatureCount);
                for (int f = 0; f < TransformFeatureCount; ++f)
                    FeatureVector.Add(0f);
            }
        }

        List<float> previousFeatures;
        void EnsurePreviousFeatures()
        {
            if (previousFeatures == null || previousFeatures.Count != TransformFeatureCount)
            {
                previousFeatures = new List<float>(TransformFeatureCount);
                for (int f = 0; f < TransformFeatureCount; ++f)
                    previousFeatures.Add(0f);
            }
            for (int f = 0; f < TransformFeatureCount; ++f)
                previousFeatures[f] = FeatureVector[f];
        }

        Vector3 featureForwardWorld;
        Vector3 featurePositionReference;
        Pose referenceWorld;

        public override void ComputeFeatures()
        {
            EnsureFeatureVector();
            EnsurePreviousFeatures();

            if (FeatureTransform)
            {
                // these can be done once for all features
                referenceWorld = ReferenceTransform.TransformPose(ReferenceOffset);
                featurePositionReference = FeatureTransform.position - referenceWorld.position;
                featureForwardWorld = FeatureTransform.TransformDirection(FeatureForwardAxis);

                for (int f = 0; f < TransformFeatureCount; ++f)
                    FeatureVector[f] = GetValueUnclamped(f);
            }
            else
            {
                Debug.Log($"{nameof(FeatureTransform)} is not set.");
            }
        }

        public float GetValueUnclamped(int featureIndex)
        {
            var featureDirection = (TransformFeatureDirection)(featureIndex % 6);
            var featureType = (TransformFeatureType)(featureIndex / 6);
            var referenceLocalAxis = Vector3.zero;
            switch (featureDirection)
            {
                case TransformFeatureDirection.Upward:
                    referenceLocalAxis = Vector3.up;
                    break;
                case TransformFeatureDirection.Downward:
                    referenceLocalAxis = Vector3.down;
                    break;
                case TransformFeatureDirection.Inward:
                    referenceLocalAxis = FeatureChirality == Chirality.Left ? Vector3.right : Vector3.left;
                    break;
                case TransformFeatureDirection.Outward:
                    referenceLocalAxis = FeatureChirality == Chirality.Left ? Vector3.left : Vector3.right;
                    break;
                case TransformFeatureDirection.Forward:
                    referenceLocalAxis = Vector3.forward;
                    break;
                case TransformFeatureDirection.Backward:
                    referenceLocalAxis = Vector3.back;
                    break;
            }

            var enableDebugging = EnableDebugVisualization && DebugFeature == (TransformFeatures)featureIndex;
            if (enableDebugging)
            {
                DebugVisualizer.DrawPose(referenceWorld, Color.red);
            }

            if (featureType == TransformFeatureType.Position)
            {
                var maskedOffset = Vector3.Scale(featurePositionReference, referenceLocalAxis);
                if (enableDebugging)
                {
                    DebugVisualizer.DrawPoint(FeatureTransform.position + maskedOffset, 0.01f, Color.blue);
                }
                var maskedValue = maskedOffset.x + maskedOffset.y + maskedOffset.z;
                return PositionScale * maskedValue;
            }

            if (featureType == TransformFeatureType.Rotation)
            {
                var referenceForwardWorld = referenceWorld.rotation * referenceLocalAxis;
                if (enableDebugging)
                {
                    DebugVisualizer.DrawLine(FeatureTransform.position, FeatureTransform.position + featureForwardWorld * 0.03f, Color.red);
                    DebugVisualizer.DrawLine(FeatureTransform.position, FeatureTransform.position + referenceForwardWorld * 0.03f, Color.green);
                }

                return RotationScale * Vector3.Dot(featureForwardWorld, referenceForwardWorld);
            }

            if (featureType == TransformFeatureType.Velocity)
            {
                var referenceForwardWorld = referenceWorld.rotation * referenceLocalAxis;
                var positionFeatureIndex = featureIndex - (int)TransformFeatures.VelocityUpward;
                var velocity = (FeatureVector[positionFeatureIndex] - previousFeatures[positionFeatureIndex]) / Time.deltaTime;
                var filteredVelocity = Mathf.Lerp(previousFeatures[featureIndex], velocity, VelocityFiltering); // blend between the old and new velocities
                if (enableDebugging)
                {
                    DebugVisualizer.DrawPoint(FeatureTransform.position + referenceForwardWorld * filteredVelocity, 0.01f, Color.blue);
                }
                return VelocityScale * filteredVelocity;
            }

            return 0f;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(TransformGestureRecognizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<TransformGestureRecognizer> { }
#endif
    }
}

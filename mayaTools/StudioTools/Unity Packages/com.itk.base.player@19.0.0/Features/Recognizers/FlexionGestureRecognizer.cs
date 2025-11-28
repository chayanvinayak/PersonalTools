using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class FlexionFeatureConfig
    {
        public Digit Digit;
        public float MinAngle = 0f;
        public float MaxAngle = 90f;
    }

    [AddComponentMenu("ITK/Base/Player/FlexionGestureRecognizer")]
    [InspectorHelp("",
                   "")]
    public class FlexionGestureRecognizer : ConfigurableGestureRecognizer<FlexionFeatureConfig>
    {
        public override string GetFeatureName(int index) => FeatureConfig[index].Digit.ToString();
        public override float GetValueUnclamped(FlexionFeatureConfig config, int featureIndex)
        {
            var hand = (Provider as HandGestureProvider).Hand;
            var finger = hand.GetFinger(config.Digit);
            var p2 = finger.GetTransform(config.Digit == Digit.Thumb ? FingerFrame.Distal : FingerFrame.Intermediate).position;
            if (config.Digit != Digit.Thumb)
            {
                p2 = Vector3.Lerp(p2, finger.GetTransform(FingerFrame.Tip).position, 0.5f);
            }
            var p1 = finger.GetTransform(config.Digit == Digit.Thumb ? FingerFrame.Intermediate : FingerFrame.Proximal).position;
            var p0 = hand.Wrist.position;
            var angle = Vector3.SignedAngle(p2 - p1, p1 - p0, config.Digit == Digit.Thumb ? (hand.Wrist.up + hand.Wrist.right).normalized: hand.Wrist.forward);
            if (EnableDebugVisualization)
            {
                DebugVisualizer.DrawPoint(p0, 0.005f, Color.red);
                DebugVisualizer.DrawPoint(p1, 0.005f, Color.green);
                DebugVisualizer.DrawPoint(p2, 0.005f, Color.blue);
                DebugVisualizer.DrawLine(p0, p1, Color.red);
                DebugVisualizer.DrawLine(p1, p2, Color.green);
            }
            return MathEx.SafeInverseLerpUnclamped(config.MinAngle, config.MaxAngle, angle, false /* typcially a > b */, 0f /* if a==b==c */);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(FlexionGestureRecognizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FlexionGestureRecognizer> { }
#endif
    }
}

using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class OppositionFeatureConfig
    {
        public Digit Digit;
        public float MinDistance = 0.01f;
        public float MaxDistance = 0.03f;
    }

    [AddComponentMenu("ITK/Base/Player/OppositionGestureRecognizer")]
    [InspectorHelp("",
                   "")]
    public class OppositionGestureRecognizer : ConfigurableGestureRecognizer<OppositionFeatureConfig>
    {
        public override string GetFeatureName(int index) => FeatureConfig[index].Digit.ToString();

        public override float GetValueUnclamped(OppositionFeatureConfig config, int featureIndex)
        {
            var hand = (Provider as HandGestureProvider).Hand;
            var handScale = hand.Wrist.localScale.x;
            var finger1 = hand.GetFinger(config.Digit);
            var finger2 = hand.Thumb;
            var p1 = finger1.GetTransform(FingerFrame.Tip).position;
            var p2 = finger2.GetTransform(FingerFrame.Tip).position;
            var unscaledDistance = Vector3.Distance(p1, p2) / handScale;
            if (EnableDebugVisualization)
            {
                DebugVisualizer.DrawPoint(p1, 0.005f, Color.red);
                DebugVisualizer.DrawPoint(p2, 0.005f, Color.green);
                DebugVisualizer.DrawLine(p1, p2, Color.blue);
            }
            return MathEx.SafeInverseLerpUnclamped(config.MaxDistance, config.MinDistance, unscaledDistance, true /* typcially a > b */, 0f /* if a==b==c */);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(OppositionGestureRecognizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<OppositionGestureRecognizer> { }
#endif
    }
}

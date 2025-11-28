using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class CurlFeatureConfig
    {
        public Digit Digit;
        public float MinDistance = 0.01f;
        public float MaxDistance = 0.05f;
    }

    [AddComponentMenu("ITK/Base/Player/CurlGestureRecognizer")]
    [InspectorHelp("",
                   "")]
    public class CurlGestureRecognizer : ConfigurableGestureRecognizer<CurlFeatureConfig>
    {
        public override string GetFeatureName(int index) => FeatureConfig[index].Digit.ToString();
        public override float GetValueUnclamped(CurlFeatureConfig config, int featureIndex)
        {
            var hand = (Provider as HandGestureProvider).Hand;
            var handScale = hand.Wrist.localScale.x;
            var finger = hand.GetFinger(config.Digit);
            var p1 = finger.GetTransform(FingerFrame.Tip).position;
            var p2 = finger.GetTransform(FingerFrame.Proximal).position;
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
        [CustomEditor(typeof(CurlGestureRecognizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<CurlGestureRecognizer> { }
#endif
    }
}

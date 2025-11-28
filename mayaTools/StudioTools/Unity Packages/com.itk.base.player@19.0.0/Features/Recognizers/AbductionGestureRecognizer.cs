using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class AbductionFeatureConfig
    {
        public Digit Digit;
        public float MinAngle = 0f;
        public float MaxAngle = 30f;
    }

    [AddComponentMenu("ITK/Base/Player/AbductionGestureRecognizer")]
    [InspectorHelp("",
                   "")]
    public class AbductionGestureRecognizer : ConfigurableGestureRecognizer<AbductionFeatureConfig>
    {
        public override string GetFeatureName(int index) => FeatureConfig[index].Digit.ToString() + ((Digit)((int)FeatureConfig[index].Digit + 1)).ToString();

        public override float GetValueUnclamped(AbductionFeatureConfig config, int featureIndex)
        {
            var hand = (Provider as HandGestureProvider).Hand;
            var finger1 = hand.GetFinger(config.Digit);
            var finger2 = hand.GetFinger((Digit)((int)config.Digit + 1));
            var tip1 = finger1.GetTransform(FingerFrame.Tip).position;
            var prox1 = finger1.GetTransform(FingerFrame.Proximal).position;
            var tip2 = finger2.GetTransform(FingerFrame.Tip).position;
            var prox2 = finger2.GetTransform(FingerFrame.Proximal).position;
            var prox = Vector3.Lerp(prox1, prox2, 0.5f);
            var v1 = tip1 - prox;
            var v2 = tip2 - prox;
            // thumb is special because it's opposable
            var axis = config.Digit == Digit.Thumb ? Vector3.Cross(v1, v2).normalized : hand.Wrist.up;
            var angle = Vector3.SignedAngle(v1, v2, axis);
            if (EnableDebugVisualization)
            {
                DebugVisualizer.DrawPoint(prox, 0.005f, Color.red);
                DebugVisualizer.DrawPoint(tip1, 0.005f, Color.green);
                DebugVisualizer.DrawPoint(tip2, 0.005f, Color.blue);
                DebugVisualizer.DrawLine(prox, tip1, Color.green);
                DebugVisualizer.DrawLine(prox, tip2, Color.blue);
                DebugVisualizer.DrawLine(prox, prox + axis * 0.03f, Color.magenta);
            }
            return MathEx.SafeInverseLerpUnclamped(config.MinAngle, config.MaxAngle, angle, false /* typcially a > b */, 0f /* if a==b==c */);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(AbductionGestureRecognizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<AbductionGestureRecognizer> { }
#endif
    }
}

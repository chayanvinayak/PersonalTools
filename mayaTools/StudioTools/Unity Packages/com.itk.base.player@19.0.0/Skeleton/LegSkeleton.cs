using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum LegFrame
    {
        Hip,
        Knee,
        Ankle,
        Toe,
        ToeTip,
        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/LegSkeleton")]
    [InspectorHelp("Exposes API for accessing leg bone transforms.",
                   "Mainly used to convert between reference frames (LegFrame and SkeletalFrame)")]
    public class LegSkeleton : DependBehavior, IProvide<Chirality>
    {
        public Chirality Chirality; // intentionally not a depend
        [Depend(Flags = DependFlags.Ancestor)] public Skeleton Skeleton;
        Chirality IProvide<Chirality>.Provide() => Chirality;

        public bool IsLeft => Chirality == Chirality.Left;

        public bool IsRight => Chirality == Chirality.Right;

        public Transform Hip;
        public Transform Knee;
        public Transform Ankle;
        public Transform Toe;
        public Transform ToeTip;

        public Transform GetTransform(LegFrame frame)
        {
            switch (frame)
            {
                case LegFrame.Hip:
                    return Hip;
                case LegFrame.Knee:
                    return Knee;
                case LegFrame.Ankle:
                    return Ankle;
                case LegFrame.Toe:
                    return Toe;
                case LegFrame.ToeTip:
                    return ToeTip;
                default:
                    return null;
            }
        }

        public SkeletalFrame GetSkeletalFrame(LegFrame frame)
        {
            switch (frame)
            {
                case LegFrame.Hip:
                    return IsLeft ? SkeletalFrame.LeftHip : SkeletalFrame.RightHip;
                case LegFrame.Knee:
                    return IsLeft ? SkeletalFrame.LeftKnee : SkeletalFrame.RightKnee;
                case LegFrame.Ankle:
                    return IsLeft ? SkeletalFrame.LeftAnkle : SkeletalFrame.RightAnkle;
                case LegFrame.Toe:
                    return IsLeft ? SkeletalFrame.LeftToe : SkeletalFrame.RightToe;
                case LegFrame.ToeTip:
                    return IsLeft ? SkeletalFrame.LeftToeTip : SkeletalFrame.RightToeTip;
                default:
                    return SkeletalFrame.NONE;
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(LegSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<LegSkeleton> { }
#endif
    }
}

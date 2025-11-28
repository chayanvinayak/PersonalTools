using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum ArmFrame
    {
        Shoulder,
        Elbow,
        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/ArmSkeleton")]
    [InspectorHelp("Exposes API for accessing arm bones within an ITK skeleton.",
                   "A human skeleton will have both a left and right arm skeleton, differentiated by the Chirality property.")]
    public class ArmSkeleton : DependBehavior, IProvide<Chirality>
    {
        public Chirality Chirality; // intentionally not a depend
        [Depend(Flags = DependFlags.Ancestor)] public Skeleton Skeleton;
        [Depend(Flags = DependFlags.Descendant)] public HandSkeleton Hand;

        Chirality IProvide<Chirality>.Provide() => Chirality;

        public bool IsLeft => Chirality == Chirality.Left;

        public bool IsRight => Chirality == Chirality.Right;

        public Transform Shoulder;
        public Transform Elbow;

        public Transform GetTransform(ArmFrame frame)
        {
            switch (frame)
            {
                case ArmFrame.Shoulder:
                    return Shoulder;
                case ArmFrame.Elbow:
                    return Elbow;
                default:
                    return null;
            }
        }

        public SkeletalFrame GetSkeletalFrame(ArmFrame frame)
        {
            switch (frame)
            {
                case ArmFrame.Shoulder:
                    return IsLeft ? SkeletalFrame.LeftShoulder : SkeletalFrame.RightShoulder;
                case ArmFrame.Elbow:
                    return IsLeft ? SkeletalFrame.LeftElbow : SkeletalFrame.RightElbow;
                default:
                    return SkeletalFrame.NONE;
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(ArmSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ArmSkeleton> { }
#endif
    }
}

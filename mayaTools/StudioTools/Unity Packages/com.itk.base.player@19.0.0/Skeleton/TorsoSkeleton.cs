using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum TorsoFrame
    {
        Hips,
        SpineLower,
        SpineMiddle,
        SpineUpper,
        Chest,
        LeftClavicle,
        RightClavicle,
        Neck,
        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/TorsoSkeleton")]
    [InspectorHelp("Provides an API for accessing Torso bone transforms",
                   "TorsoSkeleton allows you to translate between frame types and access a Transform for a TorsoFrame.")]
    public class TorsoSkeleton : DependBehavior
    {
        [Depend(Flags = DependFlags.Ancestor)] public Skeleton Skeleton;

        // Convienence accessors that are owned by Skeleton
        public ChiralSkeleton Left => Skeleton.Left;
        public ChiralSkeleton Right => Skeleton.Right;
        public ArmSkeleton LeftArm => Skeleton.LeftArm;
        public ArmSkeleton RightArm => Skeleton.RightArm;
        public LegSkeleton LeftLeg => Skeleton.LeftLeg;
        public LegSkeleton RightLeg => Skeleton.RightLeg;

        public Transform Hips;
        public Transform SpineLower;
        public Transform SpineMiddle;
        public Transform SpineUpper;
        public Transform Chest;
        public Transform LeftClavicle;
        public Transform RightClavicle;
        public Transform Neck;

        public Vector3 up => -Chest.right; // idk why the Body API spine has silly orientations.
        public Vector3 forward => Chest.up; // idk why the Body API spine has silly orientations.
        public Vector3 right => -Chest.forward; // idk why the Body API spine has silly orientations.
        public Quaternion rotation => Quaternion.LookRotation(forward, up);
        public Vector3 position => Chest.position;

        public Transform GetTransform(TorsoFrame frame)
        {
            switch (frame)
            {
                case TorsoFrame.Hips:
                    return Hips;
                case TorsoFrame.SpineLower:
                    return SpineLower;
                case TorsoFrame.SpineMiddle:
                    return SpineMiddle;
                case TorsoFrame.SpineUpper:
                    return SpineUpper;
                case TorsoFrame.Chest:
                    return Chest;
                case TorsoFrame.LeftClavicle:
                    return LeftClavicle;
                case TorsoFrame.RightClavicle:
                    return RightClavicle;
                case TorsoFrame.Neck:
                    return Neck;
                default:
                    return null;
            }
        }

        public SkeletalFrame GetSkeletalFrame(TorsoFrame frame)
        {
            switch (frame)
            {
                case TorsoFrame.Hips:
                    return SkeletalFrame.Hips;
                case TorsoFrame.SpineLower:
                    return SkeletalFrame.SpineLower;
                case TorsoFrame.SpineMiddle:
                    return SkeletalFrame.SpineMiddle;
                case TorsoFrame.SpineUpper:
                    return SkeletalFrame.SpineUpper;
                case TorsoFrame.Chest:
                    return SkeletalFrame.Chest;
                case TorsoFrame.LeftClavicle:
                    return SkeletalFrame.LeftClavicle;
                case TorsoFrame.RightClavicle:
                    return SkeletalFrame.RightClavicle;
                case TorsoFrame.Neck:
                    return SkeletalFrame.Neck;
                default:
                    return SkeletalFrame.NONE;
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(TorsoSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<TorsoSkeleton> { }
#endif
    }
}

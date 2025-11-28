using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum Chirality
    {
        Left,
        Right,
        COUNT,
        NONE = -1
    }

    [Flags]
    public enum ChiralityFlags
    {
        Left = 1 << 0,
        Right = 1 << 1,
    }

    [AddComponentMenu("ITK/Base/Player/ChiralSkeleton")]
    [InspectorHelp("Provides API for accessing the Left/Right half of a skeleton.",
                   "ChiralSkeleton doesn't 'own' bones, but simply provides convienent access to other parts of the skeleton.")]
    public class ChiralSkeleton : DependBehavior, IProvide<Chirality>
    {
        public Chirality Chirality; // intentionally not a depend
        [Depend(Flags = DependFlags.Ancestor | DependFlags.Sibling)] public Skeleton Skeleton;

        Chirality IProvide<Chirality>.Provide() => Chirality;

        // Helpers to access various frames for the left/right size of the skeleton

        [InspectorProperty]
        public ArmSkeleton Arm => Skeleton ? (Chirality == Chirality.Left ? Skeleton.LeftArm: Skeleton.RightArm) : null;

        [InspectorProperty]
        public HandSkeleton Hand => Arm ? Arm.Hand : null;


        [InspectorProperty]
        public Transform Eye => Skeleton ? (Chirality == Chirality.Left ? Skeleton.Head.LeftEye : Skeleton.Head.RightEye) : null;

        [InspectorProperty]
        public Transform Hip => Skeleton ? (Chirality == Chirality.Left ? Skeleton.LeftLeg.Hip : Skeleton.RightLeg.Hip) : null;

        [InspectorProperty]
        public Transform Shoulder => Skeleton ? (Chirality == Chirality.Left ? Skeleton.LeftArm.Shoulder : Skeleton.RightArm.Shoulder) : null;

#if UNITY_EDITOR
        [CustomEditor(typeof(ChiralSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ChiralSkeleton> { }
#endif
    }
}

using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum HeadFrame
    {
        Pivot,
        LeftEye,
        CenterEye,
        RightEye,
        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/HeadSkeleton")]
    [InspectorHelp("Provides an API for accessing Head bone transforms",
                   "HeadSkeleton allows you to translate between frame types and access a Transform for a HeadFrame.")]
    public class HeadSkeleton : DependBehavior
    {
        [Depend(Flags = DependFlags.Ancestor)] public Skeleton Skeleton;

        public Transform LeftEye;
        public Transform CenterEye;
        public Transform RightEye;
        public Transform Pivot;

        public Transform GetTransform(HeadFrame frame)
        {
            switch (frame)
            {
                case HeadFrame.Pivot:
                    return Pivot;
                case HeadFrame.LeftEye:
                    return LeftEye;
                case HeadFrame.CenterEye:
                    return CenterEye;
                case HeadFrame.RightEye:
                    return RightEye;
                default:
                    return null;
            }
        }

        public SkeletalFrame GetSkeletalFrame(HeadFrame frame)
        {
            switch (frame)
            {
                case HeadFrame.Pivot:
                    return SkeletalFrame.HeadPivot;
                case HeadFrame.LeftEye:
                    return SkeletalFrame.LeftEye;
                case HeadFrame.CenterEye:
                    return SkeletalFrame.CenterEye;
                case HeadFrame.RightEye:
                    return SkeletalFrame.RightEye;
                default:
                    return SkeletalFrame.NONE;
            }
        }

        public Vector3 GetViewPosition(Vector3 position)
        {
            return CenterEye.InverseTransformPoint(position);
        }

        public bool IsVisible (Vector3 worldPoint, float fov = 50f)
        {
            Vector3 viewPosition = GetViewPosition(worldPoint);

            return viewPosition.z > 0f &&
                   Vector3.Angle(Vector3.forward, viewPosition) < fov / 2f;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HeadSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HeadSkeleton> { }
#endif
    }
}

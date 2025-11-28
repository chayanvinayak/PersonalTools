using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Player/TransformToSkeletalFrame")]
    [InspectorHelp("Transforms a game object relative to a frame in skeleton space")]
    public class TransformToSkeletalFrame : BaseTransformTo
    {
        [Depend] public Skeleton Skeleton;
        public SkeletalFrame Frame = SkeletalFrame.CenterEye;

        public override Transform ReferenceTransform => Skeleton.GetTransform(Frame);

#if UNITY_EDITOR
        [CustomEditor(typeof(TransformToSkeletalFrame))]
        [CanEditMultipleObjects]
        public new class Editor : ITKEditor<TransformToSkeletalFrame> { }
#endif
    }
}

using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/AvatarGhostView")]
    [InspectorHelp("Represents the players ghost hand visualization for a finger tip.")]
    public class AvatarGhostView : DependBehavior
    {
        public Chirality Chirality;
        [Depend(FilterMethodName = nameof(FilterHandSkeletonController))] public HandSkeletonController HandSkeletonController;
        [Depend(Flags = DependFlags.Sibling)] public Renderer Renderer;
        public HandFrame HandFrame = HandFrame.IndexTip;

        public float MaxOpacity = 0.05f;
        public float MinDistance = 0.10f;
        public float MaxDistance = 0.15f;

        public FilterParameters ConfidenceFilterParameters;
        protected Filter<float> ConfidenceFilter;

        bool FilterHandSkeletonController(HandSkeletonController handSkeletonController) => handSkeletonController.Chirality == Chirality;

        protected override void Start()
        {
            base.Start();

            ConfidenceFilter = ConfidenceFilterParameters != null ? ConfidenceFilterParameters.CreateFilter<float>() : Filters.Identity<float>();
        }

        void LateUpdate()
        {
            var opacity = ConfidenceFilter(HandSkeletonController.HandSkeleton.Confidence, Time.deltaTime) * MaxOpacity;

            var ghostIndex = HandSkeletonController.FlattenedGhostSnapshot.Bindings.FindIndex((b) => b.HandFrame == HandFrame);
            var resolvedIndex = HandSkeletonController.FlattenedVirtualSnapshot.Bindings.FindIndex((b) => b.HandFrame == HandFrame);
            if (ghostIndex >= 0 && resolvedIndex >= 0)
            {
                var ghostBinding = HandSkeletonController.FlattenedGhostSnapshot.Bindings[ghostIndex];
                var resolvedBinding = HandSkeletonController.FlattenedVirtualSnapshot.Bindings[resolvedIndex];
                var distance = (ghostBinding.Pose.position - resolvedBinding.Pose.position).magnitude;
                opacity *= Mathf.Clamp01(MathEx.SafeInverseLerpUnclamped(MinDistance, MaxDistance, distance, false, MinDistance));
            }

            Renderer.enabled = opacity > 0.005f;
            var color = Renderer.material.color;
            Renderer.material.color = new Color(color.r, color.g, color.b, opacity);

        }

#if UNITY_EDITOR
        [CustomEditor(typeof(AvatarGhostView))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<AvatarGhostView> { }
#endif
    }
}

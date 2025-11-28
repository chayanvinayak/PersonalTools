using UnityEditor;
using UnityEngine;
using UnityEngine.Serialization;

namespace ITK
{
    [InspectorHelp("Poses a Transform relative to another Transform")]
    public abstract class BaseTransformTo : SafeEnableBehavior
    {
        public Transform ApplyTo;
        public Pose Offset;
        public bool CaptureInitialOffset = true;
        public bool CaptureOffsetOnEnable = false;

        public abstract Transform ReferenceTransform { get; }

        protected override void Awake()
        {
            base.Awake();
            if (!ApplyTo) ApplyTo = transform;
            if (CaptureInitialOffset)
                Offset = FuncMath.DiffP(ApplyTo.ToWorldPose(), ReferenceTransform.ToWorldPose());
        }

        protected override void SafeEnable()
        {
            if (CaptureOffsetOnEnable)
                Offset = FuncMath.DiffP(ApplyTo.ToWorldPose(), ReferenceTransform.ToWorldPose());
        }

        void Update()
        {
            // Updates before input routing
            ApplyPose();
        }

        void ApplyPose()
        {
            ApplyTo.SetWorldPose(Offset.GetTransformedBy(ReferenceTransform.ToWorldPose()));
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(BaseTransformTo))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<BaseTransformTo> { }
#endif
    }
}

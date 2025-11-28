using UnityEditor;
using UnityEngine;

namespace ITK
{

    [AddComponentMenu("ITK/Base/Player/TwoHandedGestureProvider")]
    [InspectorHelp("Provides gesture detection based on both hands.",
                   "Takes in gestures from both hands and builds up gesture that factor them both in.")]
    public class TwoHandedGestureProvider : GestureProvider
    {
        [Depend] public Skeleton Skeleton;
        public HandSkeleton LeftHand => Skeleton.Left.Hand;
        public HandSkeleton RightHand => Skeleton.Right.Hand;

#if UNITY_EDITOR
        [CustomEditor(typeof(TwoHandedGestureProvider))]
        [CanEditMultipleObjects]
        new public class Editor : ITKEditor<TwoHandedGestureProvider> { }
#endif
    }
}

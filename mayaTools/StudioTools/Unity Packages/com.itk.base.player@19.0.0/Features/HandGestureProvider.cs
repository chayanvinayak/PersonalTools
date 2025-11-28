using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/HandGestureProvider")]
    [InspectorHelp("Provides gesture detection based on the hand skeleton.",
                   "Takes the hand skeleton as input and does analysis of it to produce higher level features such as curl, abduction, shape, as well as gestures.")]
    public class HandGestureProvider : GestureProvider
    {
        public Chirality Chirality;
        [Depend] public Skeleton Skeleton;
        public HandSkeleton Hand => Skeleton.Chiral(Chirality).Hand;

#if UNITY_EDITOR
        [CustomEditor(typeof(HandGestureProvider))]
        [CanEditMultipleObjects]
        new public class Editor : ITKEditor<HandGestureProvider> { }
#endif
    }
}

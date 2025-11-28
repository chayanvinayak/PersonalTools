using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/Avatar")]
    [InspectorHelp("Represents a player avatar",
                   "An avatar is the visual representation of a player or NPC.  Currently we only support floating hands, but this will be expanded upon in the future.")]
    public class Avatar : DependBehavior
    {
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterLeftHand))] public AvatarHandView LeftHand;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterRightHand))] public AvatarHandView RightHand;

        bool FilterLeftHand(AvatarHandView hand) => hand.Chirality == Chirality.Left;
        bool FilterRightHand(AvatarHandView hand) => hand.Chirality == Chirality.Right;

#if UNITY_EDITOR
        [CustomEditor(typeof(Avatar))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Avatar> { }
#endif
    }
}

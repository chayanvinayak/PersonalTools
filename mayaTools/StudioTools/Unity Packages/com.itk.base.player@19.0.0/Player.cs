using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/Player")]
    [InspectorHelp("Represents the current player/user.",
                   "There is only ever one local Player, while there may be multiple Skeletons or Avatars (think: networked prototype or NPC)")]
    public class Player : DependBehavior, ISupportDependCaching
    {
        [Depend(Flags = DependFlags.Sibling)] public PresenceLocomotion Locomotion; // movement
        [Depend(Flags = DependFlags.Descendant)] public Skeleton Skeleton; // bone structure
        [Depend(Flags = DependFlags.Descendant)] public Avatar Avatar; // rendering

#if UNITY_EDITOR
        [CustomEditor(typeof(Player))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Player> { }
#endif
    }
}

using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("If you don't want your character colliding with certain layers, add this to prevent collisions")]
    public class PreventCharacterFromCollidingWithLayer : SafeEnableBehavior
    {
        [Tooltip("The Character to ignore collisions for.")]
        [Depend(Flags = DependFlags.Children)]
        public CharacterController CharacterController;

        public Layer IgnorePlayerCollisionsWithLayers = 0;

        protected override void SafeEnable()
        {
            base.SafeEnable();
            if (IgnorePlayerCollisionsWithLayers != 0)
            {
                //Debug.Log($"ignoring collisions between layers {CharacterController.gameObject.layer} and {IgnorePlayerCollisionsWithLayers.Index} {LayerMask.GetMask("UI")}");
                Physics.IgnoreLayerCollision(CharacterController.gameObject.layer, IgnorePlayerCollisionsWithLayers.Index, true);
            }
        }

        protected override void SafeDisable()
        {
            base.SafeDisable();
            if (IgnorePlayerCollisionsWithLayers != 0)
            {
                //Debug.Log($"restoring collisions between layers {CharacterController.gameObject.layer} and {IgnorePlayerCollisionsWithLayers.Index} {LayerMask.GetMask("UI")}");
                Physics.IgnoreLayerCollision(CharacterController.gameObject.layer, IgnorePlayerCollisionsWithLayers.Index, false);
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(PreventCharacterFromCollidingWithLayer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<PreventCharacterFromCollidingWithLayer> { }
#endif
    }
}

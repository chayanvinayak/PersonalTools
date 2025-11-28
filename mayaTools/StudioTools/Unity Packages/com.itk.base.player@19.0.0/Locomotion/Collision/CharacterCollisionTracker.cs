using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Tracks collisions between a character and other colliders")]
    public class CharacterCollisionTracker : DependBehavior
    {
        [Flags]
        public enum DebugVisualizationFlags
        {
            None = 0,
            Text = 1 << 0,
            Console = 1 << 1,
            // Collider =  = 1 << 2
        }

        [Group(InspectorGroups.Debugging)]
        [Depend] public DebugVisualizer DebugVisualizer;
        [Group(InspectorGroups.Debugging)]
        public DebugVisualizationFlags DebugVisualization;

        void OnControllerColliderHit(ControllerColliderHit hit)
        {
            if ((DebugVisualization & DebugVisualizationFlags.Text) != 0)
                DebugVisualizer.DrawText($"CharacterCollisionTracker colliding with {hit.collider.gameObject.name}");

            if ((DebugVisualization & DebugVisualizationFlags.Console) != 0)
                Debug.Log($"CharacterCollisionTracker colliding with {hit.collider.gameObject.name}", hit.collider.gameObject);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(CharacterCollisionTracker))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<CharacterCollisionTracker> { }
#endif
    }
}

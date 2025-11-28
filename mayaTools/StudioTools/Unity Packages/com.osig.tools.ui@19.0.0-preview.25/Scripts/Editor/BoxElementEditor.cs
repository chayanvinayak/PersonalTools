using ITK;
using ProtoKitUI.Editor.OSIG.Tools.Layout;
using UnityEditor;
using UnityEditor.EditorTools;
using UnityEngine;
using ProtoKitUI;

namespace ProtoKitUI.Editor {
    [CanEditMultipleObjects]
    [CustomEditor(typeof(ProtoKitUI.BoxElement))]
    public class BoxElementEditor :  ITKEditor<BoxElement> {
        private Color _colliderHandleColor = new Color(145f, 244f, 139f, 100f) / (float) byte.MaxValue;

        private BoxElement _boxElement;
        private SerializedProperty _hitInflation, _hoverInflation, _proximityInflation;
        private bool _baseElementShown;

        private void OnEnable() {
            _boxElement = (BoxElement)target;
            _hitInflation = serializedObject.FindProperty(nameof(BoxElement.HitInflation));
            _hoverInflation = serializedObject.FindProperty(nameof(BoxElement.HoverInflation));
            _proximityInflation = serializedObject.FindProperty(nameof(BoxElement.ProximityInflation));
        }

        public override void OnInspectorGUI() {
            serializedObject.Update();
            EditorGUILayout.PropertyField(_hitInflation, new GUIContent("Hit Inflation"));
            EditorGUILayout.PropertyField(_hoverInflation, new GUIContent("Hover Inflation"));
            EditorGUILayout.PropertyField(_proximityInflation, new GUIContent("Proximity Inflation"));
            serializedObject.ApplyModifiedProperties();

            _baseElementShown = EditorGUILayout.BeginFoldoutHeaderGroup(_baseElementShown, "Base Element");

            if (_baseElementShown) {
                base.OnInspectorGUI();
            }

            EditorGUILayout.EndFoldoutHeaderGroup();
            EditorGUILayout.HelpBox("Press C to display colliders preview", MessageType.Info);

        }

        private void OnSceneGUI() {
            if (ToolManager.activeToolType == typeof(BoxElementColliderTool)) {
                DrawCollidersPreview();
            }
        }

        private void DrawCollidersPreview() {
            DrawBounds(_boxElement.HitBounds);
            DrawBounds(_boxElement.HoverBounds);
            DrawBounds(_boxElement.ProximityBounds);
        }

        private void DrawBounds(Bounds bounds) {
            var startMatrix = Handles.matrix;
            Handles.matrix = _boxElement.transform.localToWorldMatrix;
            Handles.color = _colliderHandleColor;
            Handles.DrawWireCube(bounds.center, bounds.size);
            Handles.color = Color.white;
            Handles.matrix = startMatrix;
        }
    }
}

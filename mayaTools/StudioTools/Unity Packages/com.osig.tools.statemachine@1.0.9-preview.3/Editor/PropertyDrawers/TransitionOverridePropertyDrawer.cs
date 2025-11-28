// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(TransitionOverrideDefinition))]
  public class TransitionOverrideDefinitionPropertyDrawer : PropertyDrawer {

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      Draw(rect, property, draw: true);
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return Draw(default, property, draw: false);
    }

    private float Draw(Rect rect, SerializedProperty property, bool draw) {
      var fromProp = property.FindPropertyRelative(nameof(TransitionOverrideDefinition.FromState));
      var toProp = property.FindPropertyRelative(nameof(TransitionOverrideDefinition.ToState));
      var settingsProp = property.FindPropertyRelative(nameof(TransitionOverrideDefinition.Settings));

      DrawSingle(ref rect, fromProp, draw);
      DrawSingle(ref rect, toProp, draw);
      DrawSingle(ref rect, settingsProp, draw);

      return rect.y;
    }

    private void DrawSingle(ref Rect position, SerializedProperty property, bool draw) {
      position.height = EditorGUI.GetPropertyHeight(property, includeChildren: true);
      if (draw) {
        EditorGUI.PropertyField(position, property, includeChildren: true);
      }
      position.y += position.height;
    }
  }
}

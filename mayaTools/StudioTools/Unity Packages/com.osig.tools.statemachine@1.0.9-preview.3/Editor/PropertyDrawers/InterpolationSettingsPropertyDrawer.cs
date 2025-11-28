// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(InterpolationSettings))]
  public class InterpolationSettingsPropertyDrawer : PropertyDrawer {

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      Draw(rect, property, draw: true);
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return Draw(default, property, draw: false);
    }

    private float Draw(Rect rect, SerializedProperty property, bool draw) {
      var modeProp = property.FindPropertyRelative(InterpolationSettings.MODE_PROPERTY_NAME);
      var durationProp = property.FindPropertyRelative(InterpolationSettings.DURATION_PROPERTY_NAME);
      var curveProp = property.FindPropertyRelative(InterpolationSettings.CURVE_NAME);

      DrawSingle(ref rect, modeProp, draw);

      if (!modeProp.hasMultipleDifferentValues && modeProp.intValue == (int)InterpolationSettings.InterpolationMode.CurveWithDuration) {
        DrawSingle(ref rect, durationProp, draw);
      }

      if (!modeProp.hasMultipleDifferentValues && modeProp.intValue != (int)InterpolationSettings.InterpolationMode.Instant) {
        rect.height = EditorGUI.GetPropertyHeight(curveProp, includeChildren: true);

        if (draw) {
          EditorGUI.PropertyField(rect, curveProp, includeChildren: true);
        }

        rect.y += rect.height;
      }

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

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(OCLayoutSize), editorForChildClasses: true)]
  public class OCLayoutSizeEditor : OCLayoutComponentBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      Draw("X", "Y", "Z", DrawSizeProperties);
    }

    public static void DrawSizeProperties(SerializedProperty x, SerializedProperty y, SerializedProperty z) {
      string sizeName = nameof(OCLayoutSize.SizeOverride.Size);
      string modeName = nameof(OCLayoutSize.SizeOverride.Mode);

      var xSize = x.FindPropertyRelative(sizeName);
      var ySize = y.FindPropertyRelative(sizeName);
      var zSize = z.FindPropertyRelative(sizeName);

      var xMode = x.FindPropertyRelative(modeName);
      var yMode = y.FindPropertyRelative(modeName);
      var zMode = z.FindPropertyRelative(modeName);

      using (new GUILayout.HorizontalScope()) {
        using (new GUILayout.VerticalScope()) {
          drawSize(xSize, xMode, "Width");
          drawSize(ySize, yMode, "Height");
          drawSize(zSize, zMode, "Depth");
        }
        using (new GUILayout.VerticalScope(GUILayout.Width(90))) {
          drawMode(xMode);
          drawMode(yMode);
          drawMode(zMode);
        }
      }
    }

    private static void drawSize(SerializedProperty sizeProp, SerializedProperty modeProp, string content) {
      using (new EditorGUI.DisabledGroupScope(modeProp.hasMultipleDifferentValues ||
                                              modeProp.intValue == (int)OCLayoutSize.SizeMode.Auto)) {
        EditorGUILayout.PropertyField(sizeProp, new GUIContent(content));
      }
    }

    private static void drawMode(SerializedProperty modeProp) {
      EditorGUILayout.PropertyField(modeProp, GUIContent.none);
    }
  }
}

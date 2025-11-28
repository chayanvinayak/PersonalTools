// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

[InitializeOnLoad]
internal static class TransformResetUtil {

  private static GUIContent _iconContent;

  static TransformResetUtil() {
    if (UtilityPreferences.TransformClearUtilEnabled) {
      EditorHeaderIcons.AddForType<Transform>(DrawTransformUtil);
    }
  }

  private static void DrawTransformUtil(Rect r, Transform[] transforms) {
    if (_iconContent == null) {
      _iconContent = new GUIContent(EditorGUIUtility.IconContent("AvatarPivot"));
      _iconContent.tooltip = "Reset this transforms position, rotation, and scale.";
    }

    if (GUI.Button(r, _iconContent, EditorHeaderIcons.ButtonStyle)) {
      foreach (var transform in transforms) {
        Undo.RecordObject(transform, "Reset Transform");
        transform.localPosition = Vector3.zero;
        transform.localRotation = Quaternion.identity;
        transform.localScale = Vector3.one;
      }
    }
  }
}

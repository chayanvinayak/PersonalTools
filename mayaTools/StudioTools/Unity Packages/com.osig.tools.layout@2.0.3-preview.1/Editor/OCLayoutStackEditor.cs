// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(OCLayoutStack), editorForChildClasses: true)]
  public class OCLayoutStackEditor : OCLayoutComponentBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      Conditional("_enableScrolling", showIf: true, "_scrollDistance");
      Draw("_scrollDistance", DrawScroll);
    }

    private void DrawScroll(SerializedProperty scroll) {
      EditorGUILayout.PropertyField(scroll);

      if (serializedObject.isEditingMultipleObjects) {
        return;
      }

      var stack = target as OCLayoutStack;

      using (new GUILayout.HorizontalScope())
      using (var check = new EditorGUI.ChangeCheckScope()) {
        GUILayout.Space(EditorGUIUtility.labelWidth);
        float percent = GUILayout.HorizontalSlider(stack.ScrollPercent, 0, 1, GUILayout.Height(EditorGUIUtility.singleLineHeight));

        if (check.changed) {
          serializedObject.ApplyModifiedProperties();

          Undo.RecordObject(stack, "Set Scroll Percent");
          stack.ScrollPercent = percent;
          EditorUtility.SetDirty(stack);

          serializedObject.Update();
        }
      }
    }
  }
}

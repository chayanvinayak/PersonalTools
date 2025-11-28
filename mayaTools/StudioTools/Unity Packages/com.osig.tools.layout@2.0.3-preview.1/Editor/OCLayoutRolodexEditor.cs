// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(OCLayoutRolodex))]
  public class OCLayoutRolodexEditor : OCLayoutComponentBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      Draw("_scrollDistance", DrawScroll);
    }

    private void DrawScroll(SerializedProperty scroll) {
      EditorGUILayout.PropertyField(scroll);

      if (serializedObject.isEditingMultipleObjects) {
        return;
      }

      var rolodex = target as OCLayoutRolodex;

      using (new GUILayout.HorizontalScope())
      using (var check = new EditorGUI.ChangeCheckScope()) {
        GUILayout.Space(EditorGUIUtility.labelWidth);
        float percent = GUILayout.HorizontalSlider(rolodex.GetScrollPercent(), 0, 1, GUILayout.Height(EditorGUIUtility.singleLineHeight));

        if (check.changed) {
          serializedObject.ApplyModifiedProperties();

          Undo.RecordObject(rolodex, "Set Scroll Percent");
          rolodex.SetScrollPercent(percent);
          EditorUtility.SetDirty(rolodex);

          serializedObject.Update();
        }
      }
    }
  }
}

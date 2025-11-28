// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout {

#if !OSIG_LAYOUT_DISABLE_CUSTOM_RECT_TRANSFORM_EDITOR
  [CanEditMultipleObjects]
  [CustomEditor(typeof(RectTransform))]
#endif
  public class DrivenRectTransformEditor : Editor {

    private Editor _rtEditor;

    void OnEnable() {
      var asssembly = typeof(Editor).Assembly;
      var rtEditorType = asssembly.GetType("UnityEditor.RectTransformEditor");

      _rtEditor = Editor.CreateEditor(targets, rtEditorType);
    }

    void OnDisable() {
      DestroyImmediate(_rtEditor);
    }

    public override void OnInspectorGUI() {
      if (targets.Cast<RectTransform>().Any(r => r.GetComponent<IOCLayoutComponent>() != null)) {
        EditorGUILayout.LabelField("RectTransform is being driven by an OCLayoutComponent.");
      }

      _rtEditor.OnInspectorGUI();
    }
  }
}

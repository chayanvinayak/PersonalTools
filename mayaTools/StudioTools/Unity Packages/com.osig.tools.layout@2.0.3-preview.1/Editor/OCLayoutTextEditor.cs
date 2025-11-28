// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using UnityEditor;

namespace OSIG.Tools.Layout {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(OCLayoutText))]
  public class OCLayoutTextEditor : OCLayoutComponentBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      Draw("_x", "_y", "_z", OCLayoutSizeEditor.DrawSizeProperties);
    }

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      var components = targets.Cast<OCLayoutText>();

      if (components.Any(t => t.Text == null)) {
        EditorGUILayout.HelpBox("OCLayoutText requires a TextMeshPro component to function correctly!", MessageType.Error);
      }
    }
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {

  [CustomEditor(typeof(OCLayoutGrid))]
  public class OCLayoutGridEditor : OCLayoutComponentBaseEditor {

    private EditorTool[] _tools;

    protected override void OnEnable() {
      _tools = new EditorTool[] {
        ScriptableObject.CreateInstance<OCGridLayoutInsertionTool>(),
        ScriptableObject.CreateInstance<OCGridLayoutAdjustmentTool>(),
        ScriptableObject.CreateInstance<OCGridLayoutColumnEditTool>()
      };

      foreach (var tool in _tools) {
        (tool as OCGridLayoutToolBase).Grid = target as OCLayoutGrid;
      }

#if UNITY_2020_2_OR_NEWER
      ToolManager.SetActiveTool(_tools[0]);
#else
      EditorTools.SetActiveTool(_tools[0]);
#endif 

      base.OnEnable();
    }

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      using (new EditorGUILayout.HorizontalScope()) {
        GUILayout.FlexibleSpace();
        EditorGUILayout.EditorToolbar(_tools);
        GUILayout.FlexibleSpace();
      }
    }
  }
}

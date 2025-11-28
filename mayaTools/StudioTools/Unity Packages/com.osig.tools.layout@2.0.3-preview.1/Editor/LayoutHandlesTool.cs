// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {
  [EditorTool("Layout Gizmo", typeof(OCLayoutComponentBase))]
  public class LayoutHandlesTool : EditorTool {
    [SerializeField] Texture2D m_ToolIcon;
    GUIContent m_IconContent;

    void OnEnable() {
      m_IconContent = new GUIContent() {
        image = EditorGUIUtility.IconContent("d_Canvas Icon").image,
        text = "Layout Gizmo",
        tooltip = "Show/Hide Layout Gizmos"
      };
    }

    public override GUIContent toolbarIcon {
      get { return m_IconContent; }
    }

    [MenuItem("Protokit/Editor/Layout Gizmo _g", validate = false)]
    public static void ActiveTool() {
      if (Selection.transforms.Length != 1) return;
      if (ToolManager.activeToolType == typeof(LayoutHandlesTool)) {
        ToolManager.RestorePreviousPersistentTool();
        return;
      }

      foreach (var transform in Selection.transforms) {
        if (transform.TryGetComponent(out OCLayoutComponentBase layout)) {
          ToolManager.SetActiveTool(typeof(LayoutHandlesTool));
          return;
        }
      }
    }

    public override void OnToolGUI(EditorWindow window) {
    }
  }
}

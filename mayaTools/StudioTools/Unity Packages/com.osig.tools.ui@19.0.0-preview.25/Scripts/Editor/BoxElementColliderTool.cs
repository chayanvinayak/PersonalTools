// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace ProtoKitUI.Editor {


    namespace OSIG.Tools.Layout {
        [EditorTool("BoxElement Colliders", typeof(BoxElement))]
        public class BoxElementColliderTool : EditorTool {
            [SerializeField] Texture2D m_ToolIcon;
            GUIContent m_IconContent;

            void OnEnable() {
                m_IconContent = new GUIContent() {
                    image = EditorGUIUtility.IconContent("BoxCollider Icon").image,
                    text = "BoxElement Colliders",
                    tooltip = "Show/Hide BoxElement Colliders"
                };
            }

            public override GUIContent toolbarIcon {
                get { return m_IconContent; }
            }

            [MenuItem("Protokit/Editor/BoxElement Colliders _c", validate = false)]
            public static void ActiveTool() {
                if (Selection.transforms.Length != 1) return;
                if (ToolManager.activeToolType == typeof(BoxElementColliderTool)) {
                    ToolManager.RestorePreviousPersistentTool();
                    return;
                }

                foreach (var transform in Selection.transforms) {
                    if (transform.TryGetComponent(out BoxElement layout)) {
                        ToolManager.SetActiveTool(typeof(BoxElementColliderTool));
                        return;
                    }
                }
            }

            public override void OnToolGUI(EditorWindow window) {
            }
        }
    }

}

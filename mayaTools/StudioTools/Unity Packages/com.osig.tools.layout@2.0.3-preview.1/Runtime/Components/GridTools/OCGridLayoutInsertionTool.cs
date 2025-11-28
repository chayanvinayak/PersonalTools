// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {

  [EditorTool("Cell Insertion", typeof(OCLayoutGrid))]
  public class OCGridLayoutInsertionTool : OCGridLayoutToolBase {

    protected override string toolbarText => "Cell Insertion";
    protected override string toolbarTooltip => "Insert new cells into the grid.";

    public override void OnToolGUI(EditorWindow window) {
      base.OnToolGUI(window);

      DrawHandlesForAxis(isAxisA: true);
      DrawHandlesForAxis(isAxisA: false);

      DrawInsertButton(true, true);
      DrawInsertButton(true, false);
      DrawInsertButton(false, true);
      DrawInsertButton(false, false);
    }

    private void DrawInsertButton(bool axisA, bool negative) {
      List<OCLayoutGrid.GridSize> sizes;

      Vector3 l0, l1;
      if (axisA) {
        sizes = Grid.GetSizes(ViewAxisA);
        Grid.GetEdgeA(ViewAxis, ViewSign, negative ? 0 : Grid.GetSizes(ViewAxisA).Count, out l0, out l1);
      } else {
        sizes = Grid.GetSizes(ViewAxisB);
        Grid.GetEdgeB(ViewAxis, ViewSign, negative ? 0 : Grid.GetSizes(ViewAxisB).Count, out l0, out l1);
      }

      Vector3 center = (l0 + l1) * 0.5f;
      Vector3 adjustedCenter = center;

      if (axisA) {
        adjustedCenter[ViewAxisA] += negative ? -0.01f : 0.01f;
      } else {
        adjustedCenter[ViewAxisB] += negative ? -0.01f : 0.01f;
      }

      Vector2 guiCenter = HandleUtility.WorldToGUIPoint(center);
      Vector2 guiAdjusted = HandleUtility.WorldToGUIPoint(adjustedCenter);

      Vector2 normalizedCenter = guiCenter + (guiAdjusted - guiCenter).normalized * 45;

      Rect rect = new Rect(normalizedCenter - Vector2.one * 14, Vector2.one * 28);

      GUILayout.BeginArea(rect);
      if (GUILayout.Button(new GUIContent("+"), GUILayout.ExpandHeight(true), GUILayout.ExpandWidth(true))) {
        Undo.RecordObject(Grid, "Inserted new cell");
        EditorUtility.SetDirty(Grid);

        if (sizes.Count == 0) {
          sizes.Add(new OCLayoutGrid.GridSize() {
            Value = new Units.OCValue(0.1f, Units.OCUnits.Meters),
            Mode = OCLayoutGrid.GridSizeMode.Explicit
          });
        } else {
          if (negative) {
            sizes.Insert(0, sizes[0]);
            foreach (var child in Grid.AttachChildren) {
              Undo.RecordObject(child, "Inserted new cell");
              EditorUtility.SetDirty(child);

              child[axisA ? ViewAxisA : ViewAxisB].Min++;
              child[axisA ? ViewAxisA : ViewAxisB].Max++;

              child.SetDirty();
            }
          } else {
            sizes.Insert(sizes.Count, sizes[sizes.Count - 1]);
          }
        }

        Grid.SetDirty();
      }
      GUILayout.EndArea();
    }

    private void DrawHandlesForAxis(bool isAxisA) {
      int axis = isAxisA ? ViewAxisA : ViewAxisB;

      Handles.color = new Color(0, 0, 0, 0.5f);

      for (int i = 0; i <= Grid.GetSizes(axis).Count; i++) {
        Vector3 l0, l1;
        if (isAxisA) {
          Grid.GetEdgeA(ViewAxis, ViewSign, i, out l0, out l1);
        } else {
          Grid.GetEdgeB(ViewAxis, ViewSign, i, out l0, out l1);
        }

        Handles.DrawAAPolyLine(4, l0, l1);
      }
    }
  }
}
#endif

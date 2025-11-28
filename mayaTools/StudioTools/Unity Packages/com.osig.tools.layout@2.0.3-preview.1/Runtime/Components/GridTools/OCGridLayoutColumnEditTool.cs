// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {
  using Units;

  [EditorTool("Column Edit", typeof(OCLayoutGrid))]
  public class OCGridLayoutColumnEditTool : OCGridLayoutToolBase {
    private static readonly float guiWidth = 100;
    private static readonly float guiHeight = 63;
    private static readonly float guiLabelWidth = 30;
    private static readonly Vector2 guiSize = new Vector2(guiWidth, guiHeight);
    private static readonly Vector2 guiExtents = guiSize / 2;

    private static readonly string modifiedSpanUndoMessage = "Modified Grid Span";
    private static readonly string deletedSpanUndoMessage = "Deleted Grid Span";

    protected override string toolbarText => "Column Edit";
    protected override string toolbarTooltip => "Edit the dimensions and settings of the grid directly.";

    private bool _isSelected;
    private int _selectedA, _selectedB;
    private int _selectedAxis, _selectedSign;

    private OCUnitsContext _cachedContext = new OCUnitsContext();

    public override void OnToolGUI(EditorWindow window) {
      base.OnToolGUI(window);

      if (_selectedAxis != ViewAxis || _selectedSign != ViewSign) {
        _isSelected = false;
      }

      DrawLinesForAxis(forAxisA: true);
      DrawLinesForAxis(forAxisA: false);

      for (int da = 0; da < Grid.GetSizes(ViewAxisA).Count; da++) {
        for (int db = 0; db < Grid.GetSizes(ViewAxisB).Count; db++) {
          if (Handles.Button(Vector3.zero, Quaternion.identity, 0.0f, 0.0f, (id, pos, rot, size, e) => CellHandle(id, da, db, e))) {
            _isSelected = true;
            _selectedA = da;
            _selectedB = db;
            _selectedAxis = ViewAxis;
            _selectedSign = ViewSign;
          }
        }
      }

      if (_isSelected) {
        DrawScreenSpaceGui(true);
        DrawScreenSpaceGui(false);
      }
    }

    private Rect CalcScreenSpaceGuiRect(bool forAxisA) {
      Vector3 worldEdgeA;
      Vector3 worldEdgeB;
      if (forAxisA) {
        Grid.GetEdgeA(ViewAxis, ViewSign, _selectedA, out Vector3 aMin, out _);
        Grid.GetEdgeA(ViewAxis, ViewSign, _selectedA + 1, out Vector3 aMax, out _);

        Grid.GetEdgeB(ViewAxis, ViewSign, 0, out Vector3 b, out _);

        worldEdgeA = worldEdgeB = aMin;
        worldEdgeA[ViewAxisA] = aMin[ViewAxisA];
        worldEdgeA[ViewAxisA] = aMax[ViewAxisA];

        worldEdgeB[ViewAxisB] = b[ViewAxisB];
        worldEdgeB[ViewAxisB] = b[ViewAxisB];
      } else {
        Grid.GetEdgeB(ViewAxis, ViewSign, _selectedB + 1, out Vector3 bMin, out _);
        Grid.GetEdgeB(ViewAxis, ViewSign, _selectedB, out Vector3 bMax, out _);

        Grid.GetEdgeA(ViewAxis, ViewSign, 0, out Vector3 a, out _);

        worldEdgeA = worldEdgeB = bMin;
        worldEdgeA[ViewAxisB] = bMin[ViewAxisB];
        worldEdgeA[ViewAxisB] = bMax[ViewAxisB];

        worldEdgeB[ViewAxisA] = a[ViewAxisA];
        worldEdgeB[ViewAxisA] = a[ViewAxisA];
      }

      Vector2 guiEdgeA = HandleUtility.WorldToGUIPoint(worldEdgeA);
      Vector2 guiEdgeB = HandleUtility.WorldToGUIPoint(worldEdgeB);

      Vector2 guiEdgeDir = (guiEdgeB - guiEdgeA).normalized;
      switch (ViewAxis) {
        case 0:
          guiEdgeDir *= ViewSign;
          break;
        case 1:
        case 2:
          guiEdgeDir *= -ViewSign;
          break;
      }

      Vector2 extents00 = new Vector2(+guiExtents.x, +guiExtents.y);
      Vector2 extents01 = new Vector2(+guiExtents.x, -guiExtents.y);
      Vector2 extents10 = new Vector2(-guiExtents.x, +guiExtents.y);
      Vector2 extents11 = new Vector2(-guiExtents.x, -guiExtents.y);

      Vector2 guiEdgeNormal = Vector2.Perpendicular(guiEdgeDir).normalized;
      float distFromEdge = Mathf.Max(Vector2.Dot(guiEdgeNormal, extents00 - Vector2.Dot(guiEdgeDir, extents00) * guiEdgeDir),
                                     Vector2.Dot(guiEdgeNormal, extents01 - Vector2.Dot(guiEdgeDir, extents01) * guiEdgeDir),
                                     Vector2.Dot(guiEdgeNormal, extents10 - Vector2.Dot(guiEdgeDir, extents10) * guiEdgeDir),
                                     Vector2.Dot(guiEdgeNormal, extents11 - Vector2.Dot(guiEdgeDir, extents11) * guiEdgeDir));

      Vector2 guiEdgeCenter = (guiEdgeA + guiEdgeB) * 0.5f;
      Vector2 guiCenter = guiEdgeCenter + guiEdgeNormal * distFromEdge;

      return Rect.MinMaxRect(guiCenter.x - guiExtents.x,
                             guiCenter.y - guiExtents.y,
                             guiCenter.x + guiExtents.x,
                             guiCenter.y + guiExtents.y);
    }

    private void DrawScreenSpaceGui(bool forAxisA) {
      int axis = forAxisA ? ViewAxisA : ViewAxisB;
      var sizes = Grid.GetSizes(forAxisA ? ViewAxisA : ViewAxisB);
      int index = forAxisA ? _selectedA : _selectedB;
      var size = sizes[index];

      float prevLabel = EditorGUIUtility.labelWidth;
      EditorGUIUtility.labelWidth = guiLabelWidth;

      using (new GUILayout.AreaScope(CalcScreenSpaceGuiRect(forAxisA)))
      using (var check = new EditorGUI.ChangeCheckScope()) {

        using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
          var propRect = GUILayoutUtility.GetRect(guiWidth, EditorGUIUtility.singleLineHeight);

          _cachedContext.UpdateIfDirty(Grid.gameObject);
          OCValue.Drawer.DrawProperty(propRect, size.Value, new GUIContent("Size"), _cachedContext, val => {
            if (size.Value != val) {
              Undo.RecordObject(Grid, "Updated");
              EditorUtility.SetDirty(Grid);

              size.Value = val;
              sizes[index] = size;

              Grid.SetDirty();
            }
          });

          size.Mode = (OCLayoutGrid.GridSizeMode)EditorGUILayout.EnumPopup(size.Mode);
        }

        using (new GUILayout.HorizontalScope()) {
          GUILayout.FlexibleSpace();
          if (GUILayout.Button("x", GUILayout.ExpandWidth(false))) {
            EditorApplication.delayCall += () => DeleteCell(axis, index);
          }
          GUILayout.FlexibleSpace();
        }

        if (check.changed) {
          Undo.RecordObject(Grid, modifiedSpanUndoMessage);
          EditorUtility.SetDirty(Grid);

          sizes[index] = size;

          Grid.SetDirty();
        }
      }

      EditorGUIUtility.labelWidth = prevLabel;
    }

    private void DeleteCell(int axis, int index) {
      Undo.RecordObject(Grid, deletedSpanUndoMessage);

      foreach (var child in Grid.AttachChildren) {
        Undo.RecordObject(child, deletedSpanUndoMessage);

        if (child.GridMin[axis] > index) {
          child[axis].Min--;
        }
        if (child.GridMax[axis] > index) {
          child[axis].Max--;
        }

        EditorUtility.SetDirty(child);
        child.SetDirty();
      }

      Grid.GetSizes(axis).RemoveAt(index);
      EditorUtility.SetDirty(Grid);
      Grid.SetDirty();

      _isSelected = false;
    }

    private void CellHandle(int controlID, int da, int db, EventType eventType) {
      Grid.GetEdgeA(ViewAxis, ViewSign, da, out Vector3 aMin, out _);
      Grid.GetEdgeA(ViewAxis, ViewSign, da + 1, out Vector3 aMax, out _);

      Grid.GetEdgeB(ViewAxis, ViewSign, db, out Vector3 bMin, out _);
      Grid.GetEdgeB(ViewAxis, ViewSign, db + 1, out Vector3 bMax, out _);

      Vector3 corner00, corner01, corner10, corner11;
      corner00 = corner01 = corner10 = corner11 = aMin;

      corner00[ViewAxisA] = aMin[ViewAxisA];
      corner01[ViewAxisA] = aMin[ViewAxisA];
      corner10[ViewAxisA] = aMax[ViewAxisA];
      corner11[ViewAxisA] = aMax[ViewAxisA];

      corner00[ViewAxisB] = bMin[ViewAxisB];
      corner01[ViewAxisB] = bMax[ViewAxisB];
      corner10[ViewAxisB] = bMin[ViewAxisB];
      corner11[ViewAxisB] = bMax[ViewAxisB];

      var corners = new Vector3[] { corner00, corner10, corner11, corner01 };

      switch (eventType) {
        case EventType.Layout:
          HandleUtility.AddControl(controlID, SignedDistToClosedConvexPoly(corners));
          break;
        case EventType.Repaint:
          if (GUIUtility.hotControl == controlID) {
            Handles.color = new Color(1, 1, 1, 0.3f);
          } else if (HandleUtility.nearestControl == controlID) {
            Handles.color = new Color(1, 1, 1, 0.1f);
          } else if (_isSelected && (da == _selectedA || db == _selectedB)) {
            Handles.color = new Color(1, 1, 1, 0.065f);
          } else {
            Handles.color = new Color(0, 0, 0, 0.1f);
          }

          Handles.DrawAAConvexPolygon(corners);
          break;
      }
    }

    private void DrawLinesForAxis(bool forAxisA) {
      int axis = forAxisA ? ViewAxisA : ViewAxisB;

      Handles.color = new Color(0, 0, 0, 0.5f);

      for (int i = 0; i <= Grid.GetSizes(axis).Count; i++) {
        Vector3 l0, l1;
        if (forAxisA) {
          Grid.GetEdgeA(ViewAxis, ViewSign, i, out l0, out l1);
        } else {
          Grid.GetEdgeB(ViewAxis, ViewSign, i, out l0, out l1);
        }

        Handles.DrawAAPolyLine(4, l0, l1);
      }
    }

    /// <summary>
    /// Expects coplanar world-space in-order corners of a convex polygon.  Returns
    /// the signed screen-space distance in pixels of the mouse cursor to the nearest
    /// screen-space point on the polygon.
    /// </summary>
    private static float SignedDistToClosedConvexPoly(Vector3[] worldCorners) {
      //We might be looking at the poly from either side, so we choose two arbitrary
      //adjacent segments and check to see the screen-space angle between them.
      //Based on this angle we can know what sign to look for in the inner loop when
      //we are calculating the signed distance.
      float closedSign;
      {
        Vector2 guiCornerA = HandleUtility.WorldToGUIPoint(worldCorners[0]);
        Vector2 guiCornerB = HandleUtility.WorldToGUIPoint(worldCorners[1]);
        Vector2 guiCornerC = HandleUtility.WorldToGUIPoint(worldCorners[2]);

        Vector2 guiSegAB = guiCornerB - guiCornerA;
        Vector2 guiSegBC = guiCornerC - guiCornerB;
        closedSign = Mathf.Sign(Vector2.SignedAngle(guiSegAB, guiSegBC));
      }

      bool isInside = true;
      float minUnsignedDist = float.MaxValue;

      for (int i = 0; i < worldCorners.Length; i++) {
        Vector2 guiCornerA = HandleUtility.WorldToGUIPoint(worldCorners[i]);
        Vector2 guiCornerB = HandleUtility.WorldToGUIPoint(worldCorners[(i + 1) % worldCorners.Length]);
        Vector2 guiCornerC = Event.current.mousePosition;

        float unsignedDist = HandleUtility.DistancePointLine(Event.current.mousePosition, guiCornerA, guiCornerB);

        if (unsignedDist < minUnsignedDist) {
          minUnsignedDist = unsignedDist;
        }

        Vector2 guiSegmentAB = guiCornerB - guiCornerA;
        Vector2 guiSegmentAC = guiCornerC - guiCornerA;
        if (Mathf.Sign(Vector2.SignedAngle(guiSegmentAB, guiSegmentAC)) != closedSign) {
          isInside = false;
        }
      }

      return isInside ? -minUnsignedDist : minUnsignedDist;
    }
  }
}
#endif

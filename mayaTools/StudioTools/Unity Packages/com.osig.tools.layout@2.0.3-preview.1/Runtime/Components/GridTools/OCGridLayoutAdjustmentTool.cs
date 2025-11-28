// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {

  [EditorTool("Grid Adjustment", typeof(OCLayoutGrid))]
  public class OCGridLayoutAdjustmentTool : OCGridLayoutToolBase {

    private enum AdjustmentType {
      Nudge,
      Insert
    }

    private static readonly string adjustmentPerformedUndoMessage = "Adjusted Grid Span";
    private static readonly string insertionPerformedUndoMessage = "Inserted Grid Span";

    private int _adjustmentID = 0;
    private int _adjustmentIndex = 0;
    private int _adjustmentAxis = 0;
    private Vector3 _adjustmentOffset;
    private bool _adjustmentIsAxisA;
    private List<float> _adjustmentEdges = new List<float>();
    private AdjustmentType _adjustmentType;

    protected override string toolbarText => "Grid Adjustment";
    protected override string toolbarTooltip => "Adjust grid lines by dragging them around.";

    public override void OnToolGUI(EditorWindow window) {
      base.OnToolGUI(window);

      DrawHandlesForAxis(isAxisA: true);
      DrawHandlesForAxis(isAxisA: false);

      if (_adjustmentID != 0) {
        switch (_adjustmentType) {
          case AdjustmentType.Nudge:
            HandleNudge();
            break;
          case AdjustmentType.Insert:
            HandleInsert();
            break;
        }
      }
    }

    private MouseCursor CalcCursor(Vector3 slideDir) {
      float angle = Vector3.SignedAngle(slideDir, Camera.current.transform.right, Camera.current.transform.forward);
      if (angle < 0) angle += 180;

      if (angle < 22.5f) {
        return UnityEditor.MouseCursor.ResizeHorizontal;
      } else if (angle < 67.5f) {
        return UnityEditor.MouseCursor.ResizeUpLeft;
      } else if (angle < 112.5f) {
        return UnityEditor.MouseCursor.ResizeVertical;
      } else if (angle < 157.5f) {
        return UnityEditor.MouseCursor.ResizeUpRight;
      } else {
        return UnityEditor.MouseCursor.ResizeHorizontal;
      }
    }

    private void DrawHandlesForAxis(bool isAxisA) {
      bool shouldDrawDragableCorners;
      if (_adjustmentID != 0) {
        switch (_adjustmentType) {
          default:
          case AdjustmentType.Nudge:
            shouldDrawDragableCorners = false;
            break;
          case AdjustmentType.Insert:
            shouldDrawDragableCorners = true;
            break;
        }
      } else {
        shouldDrawDragableCorners = Event.current.control;
      }

      int axis = isAxisA ? ViewAxisA : ViewAxisB;

      for (int i = 0; i <= Grid.GetSizes(axis).Count; i++) {
        int tmpAxis = i;

        Vector3 l0, l1;
        if (isAxisA) {
          Grid.GetEdgeA(ViewAxis, ViewSign, i, out l0, out l1);
        } else {
          Grid.GetEdgeB(ViewAxis, ViewSign, i, out l0, out l1);
        }

        Vector3 slideDir = SlideDirection(axis);

        if (!shouldDrawDragableCorners &&
            (i == 0 || i == Grid.GetSizes(axis).Count)) {
          Handles.color = new Color(0, 0, 0, 0.5f);
          Handles.DrawAAPolyLine(4, l0, l1);
        } else {
          _adjustmentOffset = Handles.Slider(_adjustmentOffset,
                                             SlideDirection(axis),
                                             HandleUtility.GetHandleSize(l0),
                                             (a, b, c, d, e) => LineHandle(a, tmpAxis, axis, isAxisA, CalcCursor(slideDir), l0, l1, e),
                                             0.0f);
        }
      }
    }

    private void HandleNudge() {
      List<float> adjustedSizes = new List<float>();

      float slideAmount = Vector3.Dot(SlideDirection(_adjustmentAxis).normalized, _adjustmentOffset);

      float leftBound = _adjustmentEdges[Mathf.Max(0, _adjustmentIndex - 1)];
      float rightBound = _adjustmentEdges[Mathf.Min(_adjustmentEdges.Count - 1, _adjustmentIndex + 1)];

      List<float> adjustedEdges = new List<float>(_adjustmentEdges);
      adjustedEdges[_adjustmentIndex] += slideAmount;
      adjustedEdges[_adjustmentIndex] = Mathf.Clamp(adjustedEdges[_adjustmentIndex], leftBound, rightBound);

      var sourceSize = Grid.GetSizes(_adjustmentAxis);
      for (int i = 0; i < sourceSize.Count; i++) {
        float startSize = _adjustmentEdges[i + 1] - _adjustmentEdges[i];
        float desiredSize = adjustedEdges[i + 1] - adjustedEdges[i];

        var size = sourceSize[i];
        switch (size.Mode) {
          case OCLayoutGrid.GridSizeMode.Explicit:
            adjustedSizes.Add(desiredSize);
            break;
          case OCLayoutGrid.GridSizeMode.Fractional:
            adjustedSizes.Add(size.Value.GetMeters(Grid.UnitsContext) * desiredSize / startSize);
            break;
          default:
            throw new System.Exception();
        }
      }

      if (GUIUtility.hotControl == _adjustmentID) {
        for (int i = 0; i < adjustedSizes.Count; i++) {
          var size = sourceSize[i];
          size.HasEditorOverride = true;
          size.EditorOverride = adjustedSizes[i];
          sourceSize[i] = size;
        }
      } else {
        Undo.RecordObject(Grid, adjustmentPerformedUndoMessage);

        var sizes = Grid.GetSizes(_adjustmentAxis);

        for (int i = 0; i < sizes.Count; i++) {
          var size = sizes[i];

          size.Value = size.Value.SetFromMeters(Grid.UnitsContext, size.EditorOverride);
          size.HasEditorOverride = false;
          size.EditorOverride = default;

          sizes[i] = size;
        }

        _adjustmentID = 0;
        _adjustmentIndex = 0;
        _adjustmentOffset = Vector3.zero;
      }

      //We set the grid as dirty every frame to trigger a re-layout
      EditorUtility.SetDirty(Grid);
      Grid.SetDirty();
    }

    private void HandleInsert() {
      Vector3 l0, l1;
      if (_adjustmentIsAxisA) {
        Grid.GetEdgeA(ViewAxis, ViewSign, _adjustmentIndex, out l0, out l1);
      } else {
        Grid.GetEdgeB(ViewAxis, ViewSign, _adjustmentIndex, out l0, out l1);
      }
      Handles.FreeMoveHandle(_adjustmentOffset,
                             Quaternion.identity,
                             1.0f,
                             Vector3.zero,
                             (a, b, c, d, e) => LineHandle(a, -_adjustmentIndex, 0, false, MouseCursor.ResizeHorizontal, l0, l1, e));

      float startPos = _adjustmentEdges[_adjustmentIndex];
      float left = 0;
      float right = _adjustmentEdges[_adjustmentEdges.Count - 1];
      float newPos = Mathf.Clamp(startPos + _adjustmentOffset[_adjustmentAxis], left, right);
      _adjustmentOffset[_adjustmentAxis] = newPos - startPos;

      if (GUIUtility.hotControl != _adjustmentID) {
        Undo.RecordObject(Grid, insertionPerformedUndoMessage);

        int insertIndex = _adjustmentEdges.BinarySearch(newPos);
        if (insertIndex < 0) insertIndex = ~insertIndex;

        var sizes = Grid.GetSizes(_adjustmentAxis);

        var prevSize = sizes[insertIndex - 1];
        var prevNeg = _adjustmentEdges[insertIndex - 1];

        float prevSizeVal = prevSize.Value.GetMeters(Grid.UnitsContext);
        prevSize.Value = prevSize.Value.SetFromMeters(Grid.UnitsContext, newPos - prevNeg);

        sizes[insertIndex - 1] = prevSize;
        sizes.Insert(insertIndex, new OCLayoutGrid.GridSize() {
          Value = new Units.OCValue(prevSizeVal - (newPos - prevNeg), Units.OCUnits.Meters).ConvertUnits(Grid.UnitsContext, prevSize.Value.Units),
          Mode = prevSize.Mode
        });

        foreach (var child in Grid.AttachChildren) {
          Undo.RecordObject(child, insertionPerformedUndoMessage);

          if (child.GridMin[_adjustmentAxis] >= insertIndex) {
            child[_adjustmentAxis].Min++;
          }
          if (child.GridMax[_adjustmentAxis] >= insertIndex) {
            child[_adjustmentAxis].Max++;
          }

          EditorUtility.SetDirty(child);
        }

        EditorUtility.SetDirty(Grid);
        Grid.SetDirty();

        _adjustmentID = 0;
        _adjustmentIndex = 0;
        _adjustmentOffset = Vector3.zero;
      }
    }

    private void LineHandle(int controlID, int index, int axis, bool isAxisA, MouseCursor cursor, Vector3 p0, Vector3 p1, EventType eventType) {
      bool shouldShowCursor;
      if (_adjustmentID != 0) {
        shouldShowCursor = _adjustmentID == controlID;
      } else {
        shouldShowCursor = HandleUtility.nearestControl == controlID;
      }
      if (shouldShowCursor) {
        EditorGUIUtility.AddCursorRect(new Rect(0, 0, 50000, 50000), cursor);
      }

      switch (eventType) {
        case EventType.Layout:
          HandleUtility.AddControl(controlID, HandleUtility.DistanceToLine(p0, p1) - 10);
          break;
        case EventType.Repaint:
          if (GUIUtility.hotControl == controlID) {
            if (_adjustmentID == 0) {
              _adjustmentID = controlID;
              _adjustmentAxis = axis;
              _adjustmentIndex = index;
              _adjustmentIsAxisA = isAxisA;

              var sourceInd = Grid.GetSizes(axis);
              _adjustmentEdges.Clear();
              for (int i = 0; i <= sourceInd.Count; i++) {
                _adjustmentEdges.Add(sourceInd.Take(i).Sum(w => w.CachedFinalSize));
              }

              if (Event.current.control) {
                _adjustmentType = AdjustmentType.Insert;
              } else {
                _adjustmentType = AdjustmentType.Nudge;
              }
            }

            if (_adjustmentType == AdjustmentType.Insert) {
              p0[axis] += _adjustmentOffset[axis];
              p1[axis] += _adjustmentOffset[axis];
            }

            Handles.color = new Color(1, 1, 1, 1);
          } else if (HandleUtility.nearestControl == controlID && GUIUtility.hotControl == 0) {
            Handles.color = new Color(0.5f, 0.5f, 0.5f, 1);
          } else {
            Handles.color = new Color(0, 0, 0, 1);
          }

          Handles.DrawAAPolyLine(5, p0, p1);
          break;
      }
    }
  }
}
#endif

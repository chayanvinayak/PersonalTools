// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {

  public abstract class OCGridLayoutToolBase : EditorTool {

    [SerializeField]
    private Texture2D _iconTexture = null;

    private GUIContent _toolbarIcon;

    public override GUIContent toolbarIcon => _toolbarIcon;
    protected abstract string toolbarText { get; }
    protected abstract string toolbarTooltip { get; }

    protected int ViewAxis, ViewAxisA, ViewAxisB, ViewSign;

    private OCLayoutGrid _grid;
    public OCLayoutGrid Grid {
      get {
        if (_grid == null) {
          _grid = target as OCLayoutGrid;
        }
        return _grid;
      }
      set {
        _grid = value;
      }
    }

    public override bool IsAvailable() {
      return Selection.activeGameObject != null &&
             Selection.activeGameObject.GetComponent<OCLayoutGrid>() != null;
    }

    protected virtual void OnEnable() {
      _toolbarIcon = new GUIContent() {
        image = _iconTexture,
        text = toolbarText,
        tooltip = toolbarTooltip
      };
    }

    public override void OnToolGUI(EditorWindow window) {
      base.OnToolGUI(window);

      if (Event.current.type == EventType.Layout && !IsAvailable()) {
        DestroyImmediate(this);
        return;
      }

      CalculateViewAxis();
    }

    protected Vector3 SlideDirection(int axis) {
      Vector3 dir = Vector3.zero;
      dir[axis] = 1;
      return Grid.transform.TransformDirection(dir);
    }

    private void CalculateViewAxis() {
      List<(Vector3 dir, int axis, int sign)> axes = new List<(Vector3, int, int)>() {
                        (Grid.transform.right, 0, 1),
                        (-Grid.transform.right, 0, -1),
                        (Grid.transform.up, 1, 1),
                        (-Grid.transform.up, 1, -1),
                        (Grid.transform.forward, 2, 1),
                        (-Grid.transform.forward, 2, -1)
                    };

      float minAngle = float.MaxValue;
      foreach ((Vector3 dir, int axis, int sign) in axes) {
        float angle = Vector3.Angle(Camera.current.transform.forward, dir);
        if (angle < minAngle) {
          ViewAxis = axis;
          ViewSign = sign;
          minAngle = angle;
        }
      }

      ViewAxisA = Grid.GetAxisA(ViewAxis);
      ViewAxisB = Grid.GetAxisB(ViewAxis);
    }
  }
}
#endif

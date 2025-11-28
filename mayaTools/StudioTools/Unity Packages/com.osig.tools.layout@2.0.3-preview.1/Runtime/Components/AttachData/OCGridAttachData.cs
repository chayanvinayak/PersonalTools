// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Serialization;
#if UNITY_EDITOR
using OSIG.Tools.Utility;
using UnityEditor;
#endif

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("")]
  public class OCGridAttachData : OCInsetAttachData, IAttachData<OCLayoutGrid.AttachStruct> {

    [SerializeField]
    [FormerlySerializedAs("XRange")]
    private GridRange _xRange;

    [SerializeField]
    [FormerlySerializedAs("YRange")]
    private GridRange _yRange;

    [SerializeField]
    [FormerlySerializedAs("ZRange")]
    private GridRange _zRange;

    [Obsolete("The property XRange is deprecated, use WidthRange instead.", error: false)]
    public ref GridRange XRange {
      get {
        return ref _xRange;
      }
    }

    [Obsolete("The property YRange is deprecated, use HeightRange instead.", error: false)]
    public ref GridRange YRange {
      get {
        return ref _yRange;
      }
    }

    [Obsolete("The property ZRange is deprecated, use DepthRange instead.", error: false)]
    public ref GridRange ZRange {
      get {
        return ref _zRange;
      }
    }

    public GridRange WidthRange {
      get => _xRange;
      set {
        _xRange = value;
        SetDirty();
      }
    }

    public GridRange HeightRange {
      get => _yRange;
      set {
        _yRange = value;
        SetDirty();
      }
    }

    public GridRange DepthRange {
      get => _zRange;
      set {
        _zRange = value;
        SetDirty();
      }
    }

    public ref GridRange this[int axis] {
      get {
        switch (axis) {
          case 0:
            return ref _xRange;
          case 1:
            return ref _yRange;
          case 2:
            return ref _zRange;
          default:
            throw new Exception();
        }
      }
    }

    public Vector3Int GridMin {
      get {
        return new Vector3Int(_xRange.Min, _yRange.Min, _zRange.Min);
      }
      set {
        _xRange.Min = value.x;
        _yRange.Min = value.y;
        _zRange.Min = value.z;
      }
    }

    public Vector3Int GridMax {
      get {
        return new Vector3Int(_xRange.Max, _yRange.Max, _zRange.Max);
      }
      set {
        _xRange.Max = value.x;
        _yRange.Max = value.y;
        _zRange.Max = value.z;
      }
    }

    public Vector3Int GridPosition {
      get {
        return GridMin;
      }
    }

    public Vector3Int GridSize {
      get {
        return GridMax - GridMin;
      }
    }

    [Serializable]
    public struct GridRange {
      public int Min, Max;
    }

    private void Reset() {
      if (transform.parent?.GetComponent<OCLayoutGrid>() is OCLayoutGrid grid) {
        _xRange = new GridRange() { Min = 0, Max = grid.Widths.Count };
        _yRange = new GridRange() { Min = 0, Max = grid.Heights.Count };
        _zRange = new GridRange() { Min = 0, Max = grid.Depths.Count };
      }
    }

    public void GetAttachStruct(out OCLayoutGrid.AttachStruct t) {
      GetAttachStruct(out t.InsetData);

      var parent = transform.parent?.GetComponent<OCLayoutGrid>();
      if (parent != null) {
        _xRange.Min = Mathf.Clamp(_xRange.Min, 0, parent.Widths.Count);
        _xRange.Max = Mathf.Clamp(_xRange.Max, 0, parent.Widths.Count);

        _yRange.Min = Mathf.Clamp(_yRange.Min, 0, parent.Heights.Count);
        _yRange.Max = Mathf.Clamp(_yRange.Max, 0, parent.Heights.Count);

        _zRange.Min = Mathf.Clamp(_zRange.Min, 0, parent.Depths.Count);
        _zRange.Max = Mathf.Clamp(_zRange.Max, 0, parent.Depths.Count);
      }

      t.XRange = _xRange;
      t.YRange = _yRange;
      t.ZRange = _zRange;
    }

    public override void CopyTo(OCLayoutAttachData other) {
      if (other is OCGridAttachData data) {
        data._xRange = _xRange;
        data._yRange = _yRange;
        data._zRange = _zRange;
      }

      base.CopyTo(other);
    }

#if UNITY_EDITOR
    [CanEditMultipleObjects]
    [CustomEditor(typeof(OCGridAttachData))]
    public class Editor : EditorBase {

      private const float VALUE_WIDTH = 50;
      private const float VALUE_PADDING = 8;

      private static readonly string[] Axes = new string[] { "x", "y", "z" };
      private static GUIContent[] LabelContent;

      protected override void OnEnable() {
        base.OnEnable();

        LabelContent = new GUIContent[] {
                    new GUIContent("Width Range"),
                    new GUIContent("Height Range"),
                    new GUIContent("Depth Range")
                };

        Draw(nameof(_xRange), p => DrawGridRange(p, 0));
        Draw(nameof(_yRange), p => DrawGridRange(p, 1));
        Draw(nameof(_zRange), p => DrawGridRange(p, 2));
      }

      private void DrawGridRange(SerializedProperty prop, int axis) {
        bool canDrawRange = true;

        var grids = targets.Select(t => (t as Component).transform.parent?.GetComponent<OCLayoutGrid>());
        if (grids.Count() == 0 ||
            grids.Any(g => g == null) ||
            grids.Any(g => g != grids.First())) {
          canDrawRange = false;
        }

        if (canDrawRange) {
          var grid = grids.First();

          var minProp = prop.FindPropertyRelative(nameof(GridRange.Min));
          var maxProp = prop.FindPropertyRelative(nameof(GridRange.Max));

          var rect = GUILayoutUtility.GetRect(30.0f, EditorGUIUtility.singleLineHeight);
          var content = new GUIContent(prop.displayName);

          EditorGUI.BeginProperty(rect, content, prop);
          MinMaxSlider.Draw(rect, content, minProp, maxProp, 0, grid.GetSizes(axis).Count);
          EditorGUI.EndProperty();
        } else {
          EditorGUILayout.PropertyField(prop, includeChildren: true);
        }
      }

    }
#endif
  }
}

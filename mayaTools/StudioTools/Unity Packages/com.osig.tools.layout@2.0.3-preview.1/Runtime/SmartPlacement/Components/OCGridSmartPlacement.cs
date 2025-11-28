// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.Layout.SmartPlacement {

  [RequireComponent(typeof(OCLayoutGrid))]
  public class OCGridSmartPlacement : OCLayoutSmartPlacementBehaviourBase<OCGridAttachData> {

    private OCLayoutGrid _grid;

    protected override void Awake() {
      base.Awake();

      _grid = GetComponent<OCLayoutGrid>();
    }

    protected override void OnUpdatePlacement() {
      base.OnUpdatePlacement();

      //The grid layout component does not drive rotation, and so if the smart placement
      //requests rotation, we will simply directly apply it to the component
      if (Target.HasSetRotation) {
        Target.Component.transform.localRotation = Target.LocalRotation;
      }

      Vector3 localMin = _grid.CurrentMin + _grid.CurrentPosition;
      Vector3 localMax = _grid.CurrentMax + _grid.CurrentPosition;

      int GetIndex(IReadOnlyList<OCLayoutGrid.GridSize> sizes, int axis) {
        float t = localMin[axis];
        for (int i = 0; i < sizes.Count; i++) {
          t += sizes[i].CachedFinalSize;
          if (Target.LocalPosition[axis] < t) {
            return i;
          }
        }
        return 0;
      }

      int x = GetIndex(_grid.Widths, 0);
      int y = GetIndex(_grid.Heights, 1);
      int z = GetIndex(_grid.Depths, 2);

      var newWidth = new OCGridAttachData.GridRange() {
        Min = x,
        Max = x + 1
      };

      var newHeight = new OCGridAttachData.GridRange() {
        Min = y,
        Max = y + 1
      };

      var newDepth = new OCGridAttachData.GridRange() {
        Min = z,
        Max = z + 0
      };

      if (!newWidth.Equals(Target.AttachData.WidthRange) ||
          !newHeight.Equals(Target.AttachData.HeightRange) ||
          !newDepth.Equals(Target.AttachData.DepthRange)) {

        Target.AttachData.WidthRange = newWidth;
        Target.AttachData.HeightRange = newHeight;
        Target.AttachData.DepthRange = newDepth;

        Target.Component.GetComponent<OCLayoutAnimator>()?.HintStartAnimation();
      }
    }
  }
}

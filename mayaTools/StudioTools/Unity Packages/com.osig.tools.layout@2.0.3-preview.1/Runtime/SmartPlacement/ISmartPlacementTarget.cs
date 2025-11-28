// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.SmartPlacement {

  internal interface IPlacementHandleTarget {
    int CurrentId { get; }
    bool HasPlaced { get; }

    Vector3 LocalPosition { get; set; }
    Vector3 Position { get; set; }
    Quaternion LocalRotation { get; set; }
    Quaternion Rotation { get; set; }

    void EndPlacement();
  }
}

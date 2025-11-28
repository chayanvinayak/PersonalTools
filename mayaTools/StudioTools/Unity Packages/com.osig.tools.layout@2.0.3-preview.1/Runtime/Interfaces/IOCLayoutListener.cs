// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {

  /// <summary>
  /// Implement this interface on a MonoBehaviour to get callbacks whenever a layout operation
  /// has completed.  You can use this to build reactive components that react to layout operations.
  /// </summary>
  public interface IOCLayoutListener {

    /// <summary>
    /// Called after the component has finished performing layout on itself and all children.
    /// </summary>
    void OnApplyLayout(IOCLayoutComponent layoutComponent);
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {

  public class ScaleLayoutListener : MonoBehaviour, IOCLayoutListener {

    public void OnApplyLayout(IOCLayoutComponent layoutComponent) {
      transform.localScale = layoutComponent.CurrentSize;
    }
  }
}

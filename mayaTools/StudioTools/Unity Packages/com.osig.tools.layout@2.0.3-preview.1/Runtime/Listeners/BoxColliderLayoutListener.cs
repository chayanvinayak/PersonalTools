// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {

  [RequireComponent(typeof(BoxCollider))]
  public class BoxColliderLayoutListener : MonoBehaviour, IOCLayoutListener {

    [Tooltip("Positive values for extruding box collider in the negative Z direction, " +
             "Negative values for extruding box collider in positive Z direction.")]
    public float ExtraDepth = 0.0f;

    public void OnApplyLayout(IOCLayoutComponent layoutComponent) {
      Vector3 min = layoutComponent.CurrentPosition - layoutComponent.CurrentSize * 0.5f;
      Vector3 max = layoutComponent.CurrentPosition + layoutComponent.CurrentSize * 0.5f;

      min.z = Mathf.Min(min.z, min.z + ExtraDepth);
      max.z = Mathf.Max(max.z, max.z + ExtraDepth);

      var box = GetComponent<BoxCollider>();
      box.center = (max + min) * 0.5f;
      box.size = max - min;
    }
  }
}

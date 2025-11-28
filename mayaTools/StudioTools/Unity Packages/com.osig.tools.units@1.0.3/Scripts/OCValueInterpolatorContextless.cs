using UnityEngine;

namespace OSIG.Tools.Units {
  using Interpolators;

  public struct OCValueInterpolatorContextless : IInterpolator<OCValue> {

    public OCValue Lerp(OCValue a, OCValue b, float t) {
      if (a.Units != b.Units) {
        return t < 0.5f ? a : b;
      } else {
        return new OCValue(Mathf.Lerp(a.RawValue, b.RawValue, t), a.Units);
      }
    }
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;

public static class AnimationCurvePresets {

  public enum Preset {
    Custom = 0,

    Linear = 1,
    InQuad = 2,
    OutQuad = 3,
    InOutQuad = 4,
    InCubic = 5,
    OutCubic = 6,
    InOutCubic = 7,
    InQuart = 8,
    OutQuart = 9,
    InOutQuart = 10,
    InQuint = 11,
    OutQuint = 12,
    InOutQuint = 13,
    InSine = 14,
    OutSine = 15,
    InOutSine = 16,
    InExpo = 17,
    OutExpo = 18,
    InOutExpo = 19,
    InCirc = 20,
    OutCirc = 21,
    InOutCirc = 22,

    OSIG_Functional = 23,
    OSIG_Expressive = 24,
  }

  public static Dictionary<Preset, Vector2[]> BezierPresets = new Dictionary<Preset, Vector2[]>() {
      { Preset.Linear, new Vector2[]{ new Vector2(0.333f, 0.333f), new Vector2(0.666f, 0.666f) } },
      { Preset.InQuad, new Vector2[]{ new Vector2(0.550f, 0.085f), new Vector2(0.680f, 0.530f) } },
      { Preset.OutQuad, new Vector2[]{ new Vector2(0.250f, 0.460f), new Vector2(0.450f, 0.940f) } },
      { Preset.InOutQuad, new Vector2[]{ new Vector2(0.455f, 0.030f), new Vector2(0.515f, 0.955f) } },
      { Preset.InCubic, new Vector2[]{ new Vector2(0.550f, 0.055f), new Vector2(0.675f, 0.190f) } },
      { Preset.OutCubic, new Vector2[]{ new Vector2(0.215f, 0.610f), new Vector2(0.355f, 1.000f) } },
      { Preset.InOutCubic, new Vector2[]{ new Vector2(0.645f, 0.045f), new Vector2(0.355f, 1.000f) } },
      { Preset.InQuart, new Vector2[]{ new Vector2(0.895f, 0.030f), new Vector2(0.685f, 0.220f) } },
      { Preset.OutQuart, new Vector2[]{ new Vector2(0.165f, 0.840f), new Vector2(0.440f, 1.000f) } },
      { Preset.InOutQuart, new Vector2[]{ new Vector2(0.770f, 0.000f), new Vector2(0.175f, 1.000f) } },
      { Preset.InQuint, new Vector2[]{ new Vector2(0.755f, 0.050f), new Vector2(0.855f, 0.060f) } },
      { Preset.OutQuint, new Vector2[]{ new Vector2(0.230f, 1.000f), new Vector2(0.320f, 1.000f) } },
      { Preset.InOutQuint, new Vector2[]{ new Vector2(0.860f, 0.000f), new Vector2(0.070f, 1.000f) } },
      { Preset.InSine, new Vector2[]{ new Vector2(0.470f, 0.000f), new Vector2(0.745f, 0.715f) } },
      { Preset.OutSine, new Vector2[]{ new Vector2(0.390f, 0.575f), new Vector2(0.565f, 1.000f) } },
      { Preset.InOutSine, new Vector2[]{ new Vector2(0.445f, 0.050f), new Vector2(0.550f, 0.950f) } },
      { Preset.InExpo, new Vector2[]{ new Vector2(0.950f, 0.050f), new Vector2(0.795f, 0.035f) } },
      { Preset.OutExpo, new Vector2[]{ new Vector2(0.190f, 1.000f), new Vector2(0.220f, 1.000f) } },
      { Preset.InOutExpo, new Vector2[]{ new Vector2(1.000f, 0.000f), new Vector2(0.000f, 1.000f) } },
      { Preset.InCirc, new Vector2[]{ new Vector2(0.600f, 0.040f), new Vector2(0.980f, 0.335f) } },
      { Preset.OutCirc, new Vector2[]{ new Vector2(0.075f, 0.820f), new Vector2(0.165f, 1.000f) } },
      { Preset.InOutCirc, new Vector2[]{ new Vector2(0.785f, 0.135f), new Vector2(0.150f, 0.860f) } },
      { Preset.OSIG_Functional, new Vector2[]{ new Vector2(0.3f, 0.12f), new Vector2(0.47f, 1f) } },
      { Preset.OSIG_Expressive, new Vector2[]{ new Vector2(0.25f, 0.01f), new Vector2(0.01f, 0.99f) } },
  };
}

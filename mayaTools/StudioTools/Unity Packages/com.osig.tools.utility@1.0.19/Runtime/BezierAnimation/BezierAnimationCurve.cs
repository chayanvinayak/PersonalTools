// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

[System.Serializable]
public class BezierAnimationCurve {

  [SerializeField] private Vector2 _p0;
  [SerializeField] private Vector2 _p1;
  [SerializeField] private Vector2 _p2;
  [SerializeField] private Vector2 _p3;
  [SerializeField] private AnimationCurve _animationCurve;
  [SerializeField] private AnimationCurvePresets.Preset _preset = AnimationCurvePresets.Preset.Linear;

  public AnimationCurve AnimationCurve {
    get {
      return _animationCurve;
    }
    set {
      _animationCurve = value;
      _preset = AnimationCurvePresets.Preset.Custom;

      RecalculateSamples();
    }
  }
  public AnimationCurvePresets.Preset Preset {
    get {
      return _preset;
    }
    set {
      // set values
      var values = AnimationCurvePresets.BezierPresets[value];
      _p1 = values[0];
      _p2 = values[1];
      _preset = value;

      if (_animationCurve == null) _animationCurve = new AnimationCurve();
      AnimationCurveUtils.BezierToAnimationCurve(ref _animationCurve, P1, P2);

      RecalculateSamples();
    }
  }
  public Vector2 P1 {
    get {
      return _p1;
    }
    set {
      _preset = AnimationCurvePresets.Preset.Custom;
      _p1 = value;

      if (_animationCurve == null) _animationCurve = new AnimationCurve();
      AnimationCurveUtils.BezierToAnimationCurve(ref _animationCurve, _p1, _p2);
    }
  }
  public Vector2 P2 {
    get {
      return _p2;
    }
    set {
      _preset = AnimationCurvePresets.Preset.Custom;
      _p2 = value;

      if (_animationCurve == null) _animationCurve = new AnimationCurve();
      AnimationCurveUtils.BezierToAnimationCurve(ref _animationCurve, _p1, _p2);
    }
  }

  public BezierAnimationCurve() {
    _p0 = Vector2.zero;
    _p3 = Vector2.one;
    Preset = AnimationCurvePresets.Preset.Linear;
  }

  public static explicit operator AnimationCurve(BezierAnimationCurve bezierCurve) {
    return bezierCurve.AnimationCurve;
  }

  private float[] sampleValues = new float[BezierEasing.SplineTableSize];

  private void RecalculateSamples() {
    for (var i = 0; i < BezierEasing.SplineTableSize; ++i) {
      sampleValues[i] = BezierEasing.CalcBezier(i * BezierEasing.SampleStepSize, _p1.x, _p2.x);
    }
  }

  public float Evaluate(float t) {
    if (_preset == AnimationCurvePresets.Preset.Custom) {
      return _animationCurve.Evaluate(t);
    } else {
      return BezierEasing.CalcBezier(BezierEasing.GetTForX(t, in sampleValues, _p1, _p2), _p1.y, _p2.y);
    }
  }

  public void Evaluate(float t, out float value) {
    value = Evaluate(t);
  }

  public void Evaluate(float t, out Vector2 value) {
    value.x = t;
    value.y = Evaluate(t);
  }
}

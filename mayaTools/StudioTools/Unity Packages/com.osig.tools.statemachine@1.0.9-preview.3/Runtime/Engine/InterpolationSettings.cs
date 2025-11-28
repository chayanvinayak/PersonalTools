// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct InterpolationSettings {

    public const string MODE_PROPERTY_NAME = nameof(_mode);
    public const string DURATION_PROPERTY_NAME = nameof(_duration);
    public const string CURVE_NAME = nameof(_curve);

    public static InterpolationSettings Default() {
      return new InterpolationSettings() {
        _mode = InterpolationMode.Instant,
        _duration = 1.0f,
        _curve = new BezierAnimationCurve()
      };
    }

    public static InterpolationSettings Smooth(float time) {
      var result = Default();
      result.Duration = time;
      return result;
    }

    [SerializeField]
    private InterpolationMode _mode;
    public InterpolationMode Mode {
      get => _mode;
      set { _mode = value; }
    }

    [SerializeField]
    private float _duration;

    [SerializeField]
    private BezierAnimationCurve _curve;
    public AnimationCurve Curve {
      get {
        if (_curve == null) {
          _curve = new BezierAnimationCurve();
        }
        return _curve.AnimationCurve;
      }
      set {
        if (_curve == null) {
          _curve = new BezierAnimationCurve();
        }
        _curve.AnimationCurve = value;
      }
    }

    public float Duration {
      get {
        if (_mode == InterpolationMode.Instant) {
          return 0;
        } else {
          return _duration;
        }
      }
      set {
        if (value == 0) {
          _mode = InterpolationMode.Instant;
          _duration = 0;
        } else {
          _mode = InterpolationMode.CurveWithDuration;
          _duration = value;
        }
      }
    }

    public float Interpolate(float t) {
      switch (_mode) {
        case InterpolationMode.Instant:
          return 1;
        case InterpolationMode.CurveWithDuration:
          if (_curve == null) {
            _curve = new BezierAnimationCurve();
          }
          if (_curve.Preset == AnimationCurvePresets.Preset.Custom) {
            return _curve.AnimationCurve.Evaluate(t / _duration);
          } else {
            return _curve.Evaluate(t / _duration);
          }
        default:
          throw new Exception();
      }
    }

    public enum InterpolationMode {
      Instant,
      CurveWithDuration
    }
  }
}

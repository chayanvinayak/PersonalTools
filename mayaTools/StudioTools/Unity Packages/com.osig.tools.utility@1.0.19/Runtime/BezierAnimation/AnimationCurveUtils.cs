// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

public static class AnimationCurveUtils {

  /// <summary>
  /// Converts a 4 point Bezier curve to AnimationCurve, given p0 = (0, 0), and p3 = (1, 1)
  /// Will return an AnimationCurve with 2 keyframes, k0 at (0, 0) and k1 at (1, 1)
  /// </summary>
  /// <param name="curve"></param>
  /// <param name="p1"></param>
  /// <param name="p2"></param>
  public static void BezierToAnimationCurve(ref AnimationCurve curve, Vector2 p1, Vector2 p2) {
    p2 = Vector2.one - p2;

    var p0Tangent = p1.y / p1.x;
    var p0Weight = p0Tangent >= 1 ? p1.magnitude / p0Tangent : p1.magnitude;

    var p3Tangent = (p2.y / p2.x);
    var p3Weight = p3Tangent >= 1 ? p2.magnitude / p3Tangent : p2.magnitude;

    Keyframe k0 = new Keyframe(0f, 0f);
    k0.weightedMode = WeightedMode.Both;
    k0.outWeight = p0Weight;
    k0.outTangent = p0Tangent;

    Keyframe k1 = new Keyframe(1f, 1f);
    k1.weightedMode = WeightedMode.Both;
    k1.inTangent = p3Tangent;
    k1.inWeight = p3Weight;

    // clear all keys
    while (curve.keys != null && curve.keys.Length > 0) {
      curve.RemoveKey(0);
    }
    curve.AddKey(k0);
    curve.AddKey(k1);
  }

  /// <summary>
  /// Converts AnimationCurve to 2 Bezier control points p1 and p2, given p0 = (0, 0), and p3 = (1, 1)
  /// Assumes a 4 point Bezier curve.
  /// Assumes a 2 point AnimationCurve with keyframe 0 at (0, 0), and keyframe 1 at (1, 1)
  /// </summary>
  /// <param name="curve"></param>
  /// <param name="p1"></param>
  /// <param name="p2"></param>
  public static void AnimationCurveToBezier(AnimationCurve curve, out Vector2 p1, out Vector2 p2) {
    var k0 = curve.keys[0];
    var k0tsquare = k0.outTangent * k0.outTangent;
    var k0wsquare = k0.outWeight * k0.outWeight;
    float p1x = Mathf.Sqrt((k0wsquare * (k0.outTangent < 1 ? 1 : k0tsquare)) / (1 + k0tsquare));
    float p1y = k0.outTangent * p1x;
    p1 = new Vector2(p1x, p1y);

    var k1 = curve.keys[curve.keys.Length - 1];
    var k1tsquare = k1.inTangent * k1.inTangent;
    var k1wsquare = k1.inWeight * k1.inWeight;
    float p2x = Mathf.Sqrt((k1wsquare * (k1.inTangent < 1 ? 1 : k1tsquare)) / (1 + k1tsquare));
    float p2y = k1.inTangent * p2x;
    p2 = Vector2.one - (new Vector2(p2x, p2y));
  }
}

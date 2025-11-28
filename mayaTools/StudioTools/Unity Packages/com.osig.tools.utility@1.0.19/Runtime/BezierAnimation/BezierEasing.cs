// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

/**
 * https://github.com/gre/bezier-easing
 * BezierEasing - use bezier curve for transition easing function
 * by Gaëtan Renaudeau 2014 - 2015 – MIT License
 *
 * Translated to C# by Denys Bastov
 */
using UnityEngine;

public static class BezierEasing {
  // These values are established by empiricism with tests (tradeoff: performance VS precision)
  private const int NewtonIterations = 4;
  private const float NewtonMinSlope = 0.001f;
  private const float SubdivisionPrecision = 0.0000001f;
  private const int SubdivisionMaxIterations = 10;

  public const int SplineTableSize = 11;
  public const float SampleStepSize = 1.0f / (SplineTableSize - 1.0f);

  private static float A(float aA1, float aA2) { return 1.0f - 3.0f * aA2 + 3.0f * aA1; }
  private static float B(float aA1, float aA2) { return 3.0f * aA2 - 6.0f * aA1; }
  private static float C(float aA1) { return 3.0f * aA1; }

  // Returns x(t) given t, x1, and x2, or y(t) given t, y1, and y2.
  public static float CalcBezier(float aT, float aA1, float aA2) { return ((A(aA1, aA2) * aT + B(aA1, aA2)) * aT + C(aA1)) * aT; }

  // Returns dx/dt given t, x1, and x2, or dy/dt given t, y1, and y2.
  private static float GetSlope(float aT, float aA1, float aA2) { return 3.0f * A(aA1, aA2) * aT * aT + 2.0f * B(aA1, aA2) * aT + C(aA1); }

  private static float BinarySubdivide(float aX, float aA, float aB, float mX1, float mX2) {
    float currentX, currentT = 0f;
    int i = 0;
    do {
      currentT = aA + (aB - aA) / 2.0f;
      currentX = CalcBezier(currentT, mX1, mX2) - aX;
      if (currentX > 0.0) {
        aB = currentT;
      } else {
        aA = currentT;
      }
    } while (Mathf.Abs(currentX) > SubdivisionPrecision && ++i < SubdivisionMaxIterations);
    return currentT;
  }

  private static float NewtonRaphsonIterate(float aX, float aGuessT, float mX1, float mX2) {
    for (var i = 0; i < NewtonIterations; ++i) {
      var currentSlope = GetSlope(aGuessT, mX1, mX2);
      if (currentSlope == 0.0f) {
        return aGuessT;
      }
      var currentX = CalcBezier(aGuessT, mX1, mX2) - aX;
      aGuessT -= currentX / currentSlope;
    }
    return aGuessT;
  }

  public static float GetTForX(float aX, in float[] sampleValues, Vector2 p1, Vector2 p2) {
    var intervalStart = 0.0f;
    var currentSample = 1;
    var lastSample = SplineTableSize - 1;

    for (; currentSample != lastSample && sampleValues[currentSample] <= aX; ++currentSample) {
      intervalStart += SampleStepSize;
    }
    --currentSample;

    // Interpolate to provide an initial guess for t
    var dist = (aX - sampleValues[currentSample]) / (sampleValues[currentSample + 1] - sampleValues[currentSample]);
    var guessForT = intervalStart + dist * SampleStepSize;

    var initialSlope = GetSlope(guessForT, p1.x, p2.x);
    if (initialSlope >= NewtonMinSlope) {
      return NewtonRaphsonIterate(aX, guessForT, p1.x, p2.x);
    } else if (initialSlope == 0.0f) {
      return guessForT;
    } else {
      return BinarySubdivide(aX, intervalStart, intervalStart + BezierEasing.SampleStepSize, p1.x, p2.x);
    }
  }
}

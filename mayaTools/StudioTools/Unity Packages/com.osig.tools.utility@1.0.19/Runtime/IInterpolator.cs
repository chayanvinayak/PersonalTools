// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Interpolators {

  public interface IInterpolator<T> {
    /// <summary>
    /// Returns the *unclamped* linear interpolation from (a) to (b), given an interpolator
    /// factor (t).  Note that this is an *unclamped* interpolation, if you need clamped
    /// interpolation you should clamp t yourself before passing it in.
    /// </summary>
    T Lerp(T a, T b, float t);
  }

  public static class Interpolator<T> {

    public static readonly IInterpolator<T> Default;

    static Interpolator() {
      object GetInterpolator() {
        T t = default;
        if (t is bool) return new BoolInterpolator();
        if (t is int) return new IntInterpolator();
        if (t is float) return new FloatInterpolator();
        if (t is Vector2) return new Vector2Interpolator();
        if (t is Vector2Int) return new Vector2IntInterpolator();
        if (t is Vector3) return new Vector3Interpolator();
        if (t is Vector3Int) return new Vector3IntInterpolator();
        if (t is Vector4) return new Vector4Interpolator();
        if (t is Color) return new ColorInterpolator();
        if (t is Quaternion) return new QuaternionSlerperator();

        return new JumpInterpolator<T>();
      }

      Default = (IInterpolator<T>)GetInterpolator();
    }
  }

  public struct BoolInterpolator : IInterpolator<bool> {

    public bool Lerp(bool a, bool b, float t) {
      if (t < 0.5f) {
        return a;
      } else {
        return b;
      }
    }
  }

  public struct IntInterpolator : IInterpolator<int> {

    public int Lerp(int a, int b, float t) {
      return Mathf.RoundToInt(Mathf.LerpUnclamped(a, b, t));
    }
  }

  public struct FloatInterpolator : IInterpolator<float> {

    public float Lerp(float a, float b, float t) {
      return Mathf.LerpUnclamped(a, b, t);
    }
  }

  public struct Vector2Interpolator : IInterpolator<Vector2> {

    public Vector2 Lerp(Vector2 a, Vector2 b, float t) {
      return Vector2.LerpUnclamped(a, b, t);
    }
  }

  public struct Vector2IntInterpolator : IInterpolator<Vector2Int> {

    public Vector2Int Lerp(Vector2Int a, Vector2Int b, float t) {
      return new Vector2Int(Mathf.RoundToInt(Mathf.LerpUnclamped(a.x, b.x, t)),
                            Mathf.RoundToInt(Mathf.LerpUnclamped(a.y, b.y, t)));
    }
  }

  public struct Vector3Interpolator : IInterpolator<Vector3> {

    public Vector3 Lerp(Vector3 a, Vector3 b, float t) {
      return Vector3.LerpUnclamped(a, b, t);
    }
  }

  public struct Vector3IntInterpolator : IInterpolator<Vector3Int> {

    public Vector3Int Lerp(Vector3Int a, Vector3Int b, float t) {
      return new Vector3Int(Mathf.RoundToInt(Mathf.LerpUnclamped(a.x, b.x, t)),
                            Mathf.RoundToInt(Mathf.LerpUnclamped(a.y, b.y, t)),
                            Mathf.RoundToInt(Mathf.LerpUnclamped(a.z, b.z, t)));
    }
  }

  public struct Vector4Interpolator : IInterpolator<Vector4> {

    public Vector4 Lerp(Vector4 a, Vector4 b, float t) {
      return Vector4.LerpUnclamped(a, b, t);
    }
  }

  public struct ColorInterpolator : IInterpolator<Color> {

    public Color Lerp(Color a, Color b, float t) {
      return Color.LerpUnclamped(a, b, t);
    }
  }

  public struct QuaternionInterpolator : IInterpolator<Quaternion> {

    public Quaternion Lerp(Quaternion a, Quaternion b, float t) {
      return Quaternion.LerpUnclamped(a, b, t);
    }
  }

  public struct QuaternionSlerperator : IInterpolator<Quaternion> {

    public Quaternion Lerp(Quaternion a, Quaternion b, float t) {
      return Quaternion.SlerpUnclamped(a, b, t);
    }
  }

  public struct JumpInterpolator<T> : IInterpolator<T> {

    public T Lerp(T a, T b, float t) {
      if (t < 0.5f) {
        return a;
      } else {
        return b;
      }
    }
  }
}

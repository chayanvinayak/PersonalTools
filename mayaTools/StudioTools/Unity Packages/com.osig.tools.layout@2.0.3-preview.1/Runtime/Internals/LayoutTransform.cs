// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public struct LayoutTransform : IEquatable<LayoutTransform> {

    /// <summary>
    /// The position of the transform relative to its parent
    /// </summary>
    public Vector3 LocalPosition;

    /// <summary>
    /// The smallest corner of this layout transform, measured from parent,  NOT relative to local position
    /// </summary>
    public Vector3 MinCorner;

    /// <summary>
    /// The largest corner of this layout transform, measured from parent,  NOT relative to local position
    /// </summary>
    public Vector3 MaxCorner;

    /// <summary>
    /// The scale of the layout component.  By default this is unassigned and will not be applied, if you
    /// assign a value it will directly drive the local scale of the component transform.
    /// </summary>
    public Vector3 LocalScale {
      get {
        if (float.IsNaN(_encodedScale.x)) {
          return new Vector3(0, 0, 0);
        } else {
          return _encodedScale;
        }
      }
      set {
        if (value.x == 0 && value.y == 0 && value.z == 0) {
          _encodedScale = new Vector3(float.NaN, 0, 0);
        } else {
          _encodedScale = value;
        }
      }
    }

    /// <summary>
    /// Returns whether or not the scale will be applied to the component transform.
    /// </summary>
    public bool HasScale {
      get {
        return _encodedScale.x != 0 || _encodedScale.y != 0 || _encodedScale.z != 0;
      }
    }

    private Vector3 _encodedScale;

    /// <summary>
    /// The rotation of the layout component.  By default this is unassigned and will not be applied, if you
    /// assign a value it will directly drive the local rotation of the component transform.
    /// </summary>
    public Quaternion LocalRotation;

    /// <summary>
    /// Returns whether or not the rotation will be applied to the component transform.
    /// </summary>
    public bool HasRotation {
      get {
        return LocalRotation.x != 0 || LocalRotation.y != 0 || LocalRotation.z != 0 || LocalRotation.w != 0;
      }
    }

    public static LayoutTransform FromLocalCorners(Vector3 minCorner, Vector3 maxCorner) {
      LayoutTransform transform = default;
      transform.LocalPosition = (maxCorner + minCorner) * 0.5f;
      transform.MinCorner = minCorner;
      transform.MaxCorner = maxCorner;
      return transform;
    }

    public static LayoutTransform PositionWithSize(Vector3 localPosition, Vector3 size) {
      LayoutTransform transform = default;
      transform.LocalPosition = localPosition;
      transform.MinCorner = localPosition - size * 0.5f;
      transform.MaxCorner = localPosition + size * 0.5f;
      return transform;
    }

    public override int GetHashCode() {
      int hash = 0x37012370;
      hash += hash << 2 + hash >> 4 + LocalPosition.GetHashCode();
      hash += hash << 2 + hash >> 4 + MinCorner.GetHashCode();
      hash += hash << 2 + hash >> 4 + MaxCorner.GetHashCode();
      hash += hash << 2 + hash >> 4 + LocalRotation.GetHashCode();
      hash += hash << 2 + hash >> 4 + _encodedScale.GetHashCode();
      return hash;
    }

    public override bool Equals(object obj) {
      if (obj is LayoutTransform other) {
        return Equals(this, other);
      } else {
        return false;
      }
    }

    public bool Equals(LayoutTransform other) {
      return LocalPosition.Equals(other.LocalPosition) &&
             MinCorner.Equals(other.MinCorner) &&
             MaxCorner.Equals(other.MaxCorner) &&
             LocalRotation.Equals(other.LocalRotation) &&
             _encodedScale.Equals(other._encodedScale);
    }

    public override string ToString() {
      return PrintFull(LocalPosition) + "\n" +
             PrintFull(MinCorner) + "\n" +
             PrintFull(MaxCorner) + "\n" +
             PrintFull(LocalRotation) + "\n" +
             PrintFull(LocalScale);
    }

    private string PrintFull(Vector3 p) {
      return p.x + " : " + p.y + " : " + p.z;
    }

    private string PrintFull(Quaternion q) {
      return q.x + " : " + q.y + " : " + q.z + " : " + q.w;
    }
  }
}

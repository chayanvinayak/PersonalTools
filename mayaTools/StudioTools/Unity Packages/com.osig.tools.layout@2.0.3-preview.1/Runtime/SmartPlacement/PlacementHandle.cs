// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.Layout.SmartPlacement {

  /// <summary>
  /// You can control the target position and rotation of a smart placement using this
  /// placement handle.  You can acquire a valid placement handle by calling BeginSmartPlacement
  /// on a smart placer behavior.
  /// </summary>
  public struct PlacementHandle {

    private int _id;
    private IPlacementHandleTarget _target;

    internal PlacementHandle(int id, IPlacementHandleTarget target) {
      _id = id;
      _target = target;
    }

    /// <summary>
    /// Returns whether or not this placement handle is currently  valid.  A handle
    /// is valid after smart placement has begun, and becomes invalid once the smart
    /// placement is ended.
    /// </summary>
    public bool IsValid {
      get {
        return _target != null && _id == _target.CurrentId;
      }
    }

    /// <summary>
    /// Returns whether or not the handle has placed the target object at least once
    /// since the smart placement has started.  The transform of the target object
    /// will not be modified until this field returns true.  This field will remain
    /// true for the duration of the placement after that.
    /// </summary>
    public bool HasPlaced {
      get {
        Validate();
        return _target.HasPlaced;
      }
    }

    /// <summary>
    /// Controls the local position of the placement handle.  The local space is
    /// measured relative to the smart placement behavior.
    /// </summary>
    public Vector3 LocalPosition {
      get { Validate(); return _target.LocalPosition; }
      set { Validate(); _target.LocalPosition = value; }
    }

    /// <summary>
    /// Controls the world position of the placement handle.
    /// </summary>
    public Vector3 Position {
      get { Validate(); return _target.Position; }
      set { Validate(); _target.Position = value; }
    }

    /// <summary>
    /// Controls the local rotation of the placement handle.  The local space is
    /// measured relative to the smart placement behavior.
    /// </summary>
    public Quaternion LocalRotation {
      get { Validate(); return _target.LocalRotation; }
      set { Validate(); _target.LocalRotation = value; }
    }

    /// <summary>
    /// Controls the world rotation of the placement handle.
    /// </summary>
    public Quaternion Rotation {
      get { Validate(); return _target.Rotation; }
      set { Validate(); _target.Rotation = value; }
    }

    /// <summary>
    /// Ends the smart placement that is controlled by this handle.  Once
    /// EndPlacement is called this handle will become invalid.
    /// </summary>
    public void EndPlacement() {
      Validate();
      _target.EndPlacement();
    }

    private void Validate() {
      if (_target == null) {
        throw new InvalidOperationException("Placement handle is invalid.  Get a valid placement handle from a call to BeginSmartPlacement.");
      }
      if (_id != _target.CurrentId) {
        throw new InvalidOperationException("Placement handle is no longer valid.  Once EndSmartPlacement is called, the handle becomes invalid.");
      }
    }
  }
}

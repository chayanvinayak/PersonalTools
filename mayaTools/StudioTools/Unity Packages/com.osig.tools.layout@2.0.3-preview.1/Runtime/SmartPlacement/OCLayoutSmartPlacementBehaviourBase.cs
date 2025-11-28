// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.Layout.SmartPlacement {
  using Internals;

  public class OCLayoutSmartPlacementBehaviourBase<AttachDataT> : MonoBehaviour, ILayoutSmartPlacement, IOCLayoutListener where AttachDataT : OCLayoutAttachData {

    #region PUBLIC API

    [SerializeField]
    [Tooltip("When smart placement begins for a target, this attach data will be copied onto the target.  This can " +
             "be useful when you want every child of this object to have a specific attach data.")]
    private AttachDataT _defaultAttachData = null;

    public PlacementHandle BeginSmartPlacement(OCLayoutComponentBase target, bool useDefaultAttachData = true) {
      if (target == null) {
        throw new NullReferenceException($"Cannot begin smart placement because you passed in a null target.");
      }
      if (Target.IsPlacing) {
        throw new InvalidOperationException("Cannot begin smart placement because smart placement has already begun!  Finish the smart placement first.");
      }
      if (target.transform.parent != transform) {
        throw new InvalidOperationException($"Cannot begin smart placement because the target object is not a child of {transform}.  Try setting the parent first.");
      }

      Target.Reset(target);

      if (Target.AttachData == null) {
        throw new InvalidOperationException($"Unexpected error, attach data was not of type {typeof(AttachDataT)}");
      }

      if (_defaultAttachData != null && useDefaultAttachData) {
        _defaultAttachData.CopyTo(Target.AttachData);
      }

      OnBeginPlacement();

      return new PlacementHandle(Target.CurrentId, Target);
    }

    #endregion

    #region PROTECTED API

    protected TargetData Target { get; private set; }

    protected virtual void OnBeginPlacement() {
      OCLayoutSingletonDriver.OnPreLayoutUpdate += OnUpdatePlacement;
    }

    protected virtual void OnUpdatePlacement() { }

    protected virtual void OnEndPlacement() {
      OCLayoutSingletonDriver.OnPreLayoutUpdate -= OnUpdatePlacement;
    }

    protected virtual void Awake() {
      Target = new TargetData(this);
    }

    protected virtual void OnDisable() {
      OCLayoutSingletonDriver.OnPreLayoutUpdate -= OnUpdatePlacement;
    }

    public virtual void OnApplyLayout(IOCLayoutComponent layoutComponent) {
#if UNITY_EDITOR
      if (!Application.isPlaying) {
        return;
      }
#endif

      _mostRecentPlacementId = Target.CurrentId;
    }

    protected class TargetData : IPlacementHandleTarget {

      private readonly OCLayoutSmartPlacementBehaviourBase<AttachDataT> _behaviour;

      public OCLayoutComponentBase Component;
      public AttachDataT AttachData;

      public bool IsPlacing = false;
      public int CurrentId { get; set; } = 1;
      public bool HasPlaced => _behaviour._mostRecentPlacementId == CurrentId;

      public Vector3 LocalPosition { get; set; }
      public Vector3 Position { get => _behaviour.transform.TransformPoint(LocalPosition); set => LocalPosition = _behaviour.transform.InverseTransformPoint(value); }

      private Quaternion? _localRotation;
      public Quaternion LocalRotation {
        get => _localRotation.HasValue ? _localRotation.Value : Quaternion.identity;
        set {
          _localRotation = value;
        }
      }
      public Quaternion Rotation { get => _behaviour.transform.rotation * LocalRotation; set => LocalRotation = Quaternion.Inverse(_behaviour.transform.rotation) * value; } //TODO: correct math!

      /// <summary>
      /// Returns whether or not the rotation has been assigned by the PlacementHandle, this will
      /// always return false until the first time the LocalRotation or the Rotation property has
      /// been assigned in the PlacementHandle, you can use this to conditionally drive rotation
      /// of certain layout components.
      /// </summary>
      public bool HasSetRotation => _localRotation.HasValue;

      public TargetData(OCLayoutSmartPlacementBehaviourBase<AttachDataT> behaviour) {
        _behaviour = behaviour;
      }

      internal void Reset(OCLayoutComponentBase target) {
        IsPlacing = true;
        Component = target;
        AttachData = target.GetComponent<AttachDataT>();

        LocalPosition = Vector3.zero;
        _localRotation = null;
      }

      public void EndPlacement() {
        IsPlacing = false;
        CurrentId++;

        _behaviour.OnEndPlacement();
      }
    }

    #endregion

    #region IMPLEMENTATION

    private int _mostRecentPlacementId;

    #endregion
  }
}

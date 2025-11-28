// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Animator")]
  public class OCLayoutAnimator : OCLayoutComponentGeneric<OCLayoutAnimator.Logic, OCLayoutAnimator.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutAnimator.AttachStruct>, OCAnimatorAttachData> {

    #region PROPERTIES

    [SerializeField]
    [Tooltip("The amount of time in seconds the animation will take before completing.  After an animation is started it will always " +
             "finish within this time, regardless of the distance to travel.")]
    private float _animationTime = 0.14f;
    public float AnimationTime {
      get => _animationTime;
      set => _animationTime = value;
    }

    [SerializeField]
    private AnimationSettings _triggers = new AnimationSettings();
    public bool AnimateOnReparent {
      get => _triggers.AnimateOnReparent;
      set => _triggers.AnimateOnReparent = value;
    }

    public bool AnimateOnHint {
      get => _triggers.AnimateOnHint;
      set => _triggers.AnimateOnHint = value;
    }

    [SerializeField]
    private BezierAnimationCurve _curve = default;
    public BezierAnimationCurve Curve {
      get => _curve;
      set => _curve = value;
    }

    [Serializable]
    private class AnimationSettings {

      [Tooltip("Whether or not to automatically start an animation when the component gets re-parented.")]
      public bool AnimateOnReparent = true;

      [Tooltip("Whether or not to automatically start an animation when a hint is generated.  Hints are generated " +
               "by many layout components automatically to help animation work as expected by default.")]
      public bool AnimateOnHint = true;

    }

    #endregion

    #region PUBLIC API

    /// <summary>
    /// Generate an animation hint for this animator component.  If this component is configured to accept
    /// animation hints, a new animation will be started right away.
    /// </summary>
    public void HintStartAnimation() {
      if (_triggers.AnimateOnHint) {
        StartAnimation();
      }
    }

    /// <summary>
    /// Starts an animation of this components children.  It will record the current position of the children, and
    /// animate them to match this component over a period of time. For example, consider the component at position A.
    /// StartAnimation is called, and then the component is moved to position B.  The children of this component will
    /// animate from position A to position B over time.
    /// 
    /// It is typical to call StartAnimation before a large change like a re-parent or a reorder, to allow the children
    /// to smoothly animate to the new position instead of snapping.
    /// </summary>
    public void StartAnimation() {
#if UNITY_EDITOR
      //No animation at edit time
      if (!Application.isPlaying) {
        return;
      }
#endif

      //Can't start animating until we've been laid out at least once
      if (!_hasPlacedOnce) {
        return;
      }

      var logic = LogicInstance;

      if (Time.time > logic.ToTime) {
        logic.PersistLocalMin = CurrentMin + transform.localPosition;
        logic.PersistLocalMax = CurrentMax + transform.localPosition;
        logic.InterpLocalMin = CurrentMin + transform.localPosition;
        logic.InterpLocalMax = CurrentMax + transform.localPosition;
      } else {
        logic.PersistLocalMin = logic.InterpLocalMin;
        logic.PersistLocalMax = logic.InterpLocalMax;
      }

      logic.FromTime = Time.time;
      logic.ToTime = Time.time + _animationTime;
      LogicInstance = logic;

      SetDirty();
    }

    #endregion

    #region IMPLEMENTATION

    private Vector3 _worldMin, _worldMax;
    private Vector3 _interpMin, _interpMax;
    private bool _hasPlacedOnce = false;

    protected override void OnEnable() {
      base.OnEnable();

      _hasPlacedOnce = false;
    }

    private void OnBeforeTransformParentChanged() {
      _worldMin = transform.parent?.TransformPoint(LogicInstance.PersistLocalMin) ?? LogicInstance.PersistLocalMin;
      _worldMax = transform.parent?.TransformPoint(LogicInstance.PersistLocalMax) ?? LogicInstance.PersistLocalMax;
      _interpMin = transform.parent?.TransformPoint(LogicInstance.InterpLocalMin) ?? LogicInstance.InterpLocalMin;
      _interpMax = transform.parent?.TransformPoint(LogicInstance.InterpLocalMax) ?? LogicInstance.InterpLocalMax;
    }

    protected override void OnTransformParentChanged() {
      base.OnTransformParentChanged();

      var logic = LogicInstance;
      logic.PersistLocalMin = transform.parent?.InverseTransformPoint(_worldMin) ?? _worldMin;
      logic.PersistLocalMax = transform.parent?.InverseTransformPoint(_worldMax) ?? _worldMax;
      logic.InterpLocalMin = transform.parent?.InverseTransformPoint(_interpMin) ?? _interpMin;
      logic.InterpLocalMax = transform.parent?.InverseTransformPoint(_interpMax) ?? _interpMax;
      LogicInstance = logic;

      if (_triggers.AnimateOnReparent) {
        StartAnimation();
      }
    }

    protected internal override void OnLayoutUpdate() {
      base.OnLayoutUpdate();

      //If we have not yet reached the end of the animation, dirty the layout right away
      //so that we get updated next frame.
      if (Time.time < LogicInstance.ToTime) {
        SetDirty();
      }

      _hasPlacedOnce = true;
    }

    protected override void OnCreateLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<OCLayoutAnimator.AttachStruct> attachLogic) {
      base.OnCreateLogic(ref logic, ref attachLogic);

      if (_curve == null) {
        _curve = new BezierAnimationCurve();
      }

      logic.Curve = _curve.AnimationCurve;
    }

    public struct Logic : ILayoutLogic<OCLayoutAnimator.AttachStruct> {

      public Vector3 PersistLocalMin, PersistLocalMax;
      public Vector3 InterpLocalMin, InterpLocalMax;
      public AnimationCurve Curve;

      public float FromTime, ToTime;

      public void LayoutPass1(Pass1Data<OCLayoutAnimator.AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
        minSize = maxSize = Vector3.zero;
        for (int i = 0; i < children.Length; i++) {
          minSize = Vector3.Max(minSize, children.MinSizes[i]);
          maxSize = Vector3.Max(maxSize, children.MaxSizes[i]);
        }
      }

      public void LayoutPass2(Pass2Data<OCLayoutAnimator.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        for (int i = 0; i < children.Length; i++) {
          children.ProposedSizes[i] = proposedSize;
        }
      }

      public void LayoutPass3(Pass3Data<OCLayoutAnimator.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        finalSize = Vector3.zero;
        for (int i = 0; i < children.Length; i++) {
          finalSize = Vector3.Max(finalSize, children.FinalSizes[i]);
        }
      }

      public void LayoutPass4(Pass4Data<OCLayoutAnimator.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        float t = Mathf.InverseLerp(FromTime, ToTime, children.Time);

        //TODO: burst compatible version of curve eval
        //      maybe bezier curve only? no custom curve?
        t = Curve.Evaluate(t);

        if (children.Time >= ToTime) {
          t = 1;
        }

        InterpLocalMin = Vector3.Lerp(PersistLocalMin, transform.MinCorner, t);
        InterpLocalMax = Vector3.Lerp(PersistLocalMax, transform.MaxCorner, t);

        for (int i = 0; i < children.Length; i++) {
          if (children.Data[i].AnimationEnabled) {
            children.Transforms[i] = new LayoutTransform() {
              LocalPosition = (InterpLocalMin + InterpLocalMax) * 0.5f - transform.LocalPosition,
              MinCorner = InterpLocalMin - transform.LocalPosition,
              MaxCorner = InterpLocalMax - transform.LocalPosition
            };
          } else {
            children.Transforms[i] = new LayoutTransform() {
              LocalPosition = Vector3.zero,
              MinCorner = transform.MinCorner - transform.LocalPosition,
              MaxCorner = transform.MaxCorner - transform.LocalPosition
            };
          }
        }
      }
    }

    public struct AttachStruct : IAttachStruct, IAttachData<OCLayoutInset.AttachStruct> {
      public OCLayoutInset.AttachStruct InsetStruct;
      public bool AnimationEnabled;

      public void GetAttachStruct(out OCLayoutInset.AttachStruct t) {
        t = InsetStruct;
      }
    }

    #endregion
  }
}

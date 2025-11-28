// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using Unity.Burst;
using Unity.Jobs;

namespace OSIG.Tools.Layout {
  using Units;
  using UnityEngine.Serialization;
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Stack")]
  public class OCLayoutStack : OCLayoutComponentGeneric<OCLayoutStack.Logic, OCLayoutStack.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutStack.AttachStruct>, OCStackAttachData> {

    public event Action OnContentLengthChanged;

    [SerializeField]
    [FormerlySerializedAs("Direction")]
    private StackDirection _direction;

    [SerializeField]
    [FormerlySerializedAs("Spacing")]
    private OCValue _spacing;

    [SerializeField]
    [FormerlySerializedAs("EnableScrolling")]
    private bool _enableScrolling = false;

    [SerializeField]
    private OCValue _scrollDistance = default;

    public bool EnableScrolling {
      get => _enableScrolling;
      set {
        _enableScrolling = value;
        if (_enableScrolling) {
          RegisterRequestForPropagatingLayoutUpdatesToDescendants(this);
        } else {
          UnregisterRequestForPropogatingLayoutUpdatesToDescendants(this);
        }
        SetDirty();
      }
    }

    public StackDirection Direction {
      get => _direction;
      set {
        _direction = value;
        SetDirty();
      }
    }

    public float ScrollPercent {
      get {
        float scrollLength = LogicInstance.TotalScrollLength;
        if (Mathf.Approximately(scrollLength, 0)) {
          return 0;
        } else {
          return _scrollDistance.GetMeters(UnitsContext) / LogicInstance.TotalScrollLength;
        }
      }
      set {
        _scrollDistance.SetFromMeters(UnitsContext, value * LogicInstance.TotalScrollLength);
        SetDirty();
      }
    }

    [Obsolete("The property Spacing is deprecated, use ChildSpacing instead.", error: false)]
    public ref OCValue Spacing => ref _spacing;

    public OCValue ChildSpacing {
      get => _spacing;
      set {
        _spacing = value;
        SetDirty();
      }
    }

    public void SetSpacing(float pixels) {
      ChildSpacing = pixels.AsPixels();
    }

    public void SetSpacing(string value) {
      ChildSpacing = OCValue.Parse(value);
    }

    public void SetScrollDistance(float pixels) {
      SetScrollDistance(pixels.AsPixels());
    }

    public void SetScrollDistance(string value) {
      SetScrollDistance(OCValue.Parse(value));
    }

    public void SetScrollDistance(OCValue value) {
      _scrollDistance = value;
      SetDirty();
    }

    public OCValue GetScrollDistance() {
      return _scrollDistance;
    }

    public void SetScrollPercent(float percent) {
      ScrollPercent = percent;
    }

    public override LayoutRoutineDelegate GetLayoutRoutine() {
      return arg => new PassJob() { Args = arg }.Run();
    }

#if LAYOUT_BURST_PRESENT
    [BurstCompile]
#endif
    public unsafe struct PassJob : IJob {
      public LayoutRoutineArgs Args;
      public void Execute() => LayoutRoutine(Args);
    }

    /// <summary>
    /// Returns the length of the children content in Meters.
    /// If the stack has scrolling enabled, this will be the size of the child content.
    /// If the stack has scrolling disabled, this will be the size of the stack itself.
    /// </summary>
    public float ContentLength {
      get {
        if (EnableScrolling) {
          return LogicInstance.TotalContentLength;
        } else {
          return CurrentSize[Axis];
        }
      }
    }

    /// <summary>
    /// Returns the size of the children content in Meters.
    /// If the stack has scrolling enabled, this will be the size of the child content.
    /// If the stack has scrolling disabled, this will be the size of the stack itself.
    /// </summary>
    public Vector3 ContentSize {
      get {
        Vector3 result = CurrentSize;
        if (EnableScrolling) {
          result[Axis] = LogicInstance.TotalContentLength;
        }
        return result;
      }
    }

    /// <summary>
    /// Returns the amount of scroll distance that can be performed by this stack, in Meters.
    /// For example, if the stack is 5 meters tall, and its content is 7 meters tall, this
    /// would mean that the scroll length is 2 meters.
    /// </summary>
    public float ScrollLength {
      get {
        if (EnableScrolling) {
          return LogicInstance.TotalContentLength - CurrentSize[Axis];
        } else {
          return 0;
        }
      }
    }

    public enum StackDirection {
      LeftToRight,
      RightToLeft,
      TopToBottom,
      BottomToTop,
      BackToFront,
      FrontToBack
    }

    public int Axis {
      get {
        switch (Direction) {
          case StackDirection.LeftToRight:
          case StackDirection.RightToLeft:
            return 0;
          case StackDirection.TopToBottom:
          case StackDirection.BottomToTop:
            return 1;
          case StackDirection.BackToFront:
          case StackDirection.FrontToBack:
            return 2;
          default:
            throw new System.Exception();
        }
      }
    }

    public int Norm0 {
      get {
        return (Axis + 1) % 3;
      }
    }

    public int Norm1 {
      get {
        return (Axis + 2) % 3;
      }
    }

    public bool IsNegativeToPositive {
      get {
        return _direction == StackDirection.LeftToRight ||
               _direction == StackDirection.BottomToTop ||
               _direction == StackDirection.FrontToBack;
      }
    }

    private float _cachedContentLength;

    protected override void OnUpdateLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<AttachStruct> attachLogic) {
      logic.Direction = Direction;
      logic.Axis = Axis;
      logic.Norm0 = Norm0;
      logic.Norm1 = Norm1;

      logic.SingleSpacing = ChildSpacing.GetMeters(UnitsContext);
      logic.TotalSpacing = LogicInstance.SingleSpacing * Mathf.Max(0, Children.Count - 1);

      logic.EnableScrolling = EnableScrolling;
      logic.ScrollDistance = _scrollDistance.GetMeters(UnitsContext);
    }

    protected override void OnEnable() {
      base.OnEnable();

      if (_enableScrolling) {
        RegisterRequestForPropagatingLayoutUpdatesToDescendants(this);
      } else {
        UnregisterRequestForPropogatingLayoutUpdatesToDescendants(this);
      }
    }

    protected override void OnValidate() {
      _spacing = _spacing < 0 ? new OCValue(0.0f, _spacing.Units) : _spacing;

      if (_enableScrolling) {
        RegisterRequestForPropagatingLayoutUpdatesToDescendants(this);
      } else {
        UnregisterRequestForPropogatingLayoutUpdatesToDescendants(this);
      }

      base.OnValidate();
    }

    protected internal override void OnLayoutUpdate() {
      base.OnLayoutUpdate();

      if (!Mathf.Approximately(LogicInstance.TotalContentLength, _cachedContentLength)) {
        _cachedContentLength = LogicInstance.TotalContentLength;

        if (OnContentLengthChanged != null) {
          OnContentLengthChanged();
        }
      }
    }

    protected override void OnTransformChildrenChanged() {
      base.OnTransformChildrenChanged();

      foreach (var child in Children) {
        child.GetComponent<OCLayoutAnimator>()?.HintStartAnimation();
      }
    }

    public struct Logic : ILayoutLogic<AttachStruct> {

      public StackDirection Direction;

      public int Axis;
      public int Norm0;
      public int Norm1;

      public float SingleSpacing;
      public float TotalSpacing;
      public float TotalContentLength;
      public float TotalScrollLength;

      public bool EnableScrolling;
      public float ScrollDistance;

      public void LayoutPass1(Pass1Data<AttachStruct> Children, out Vector3 minSize, out Vector3 maxSize) {
        minSize = Vector3.zero;
        maxSize = Vector3.zero;

        for (int i = 0; i < Children.Length; i++) {

          minSize[Axis] += Children.MinSizes[i][Axis];
          minSize[Norm0] = Mathf.Max(minSize[Norm0], Children.MinSizes[i][Norm0]);
          minSize[Norm1] = Mathf.Max(minSize[Norm1], Children.MinSizes[i][Norm1]);

          maxSize[Axis] += Children.MaxSizes[i][Axis];
          maxSize[Norm0] = Mathf.Max(maxSize[Norm0], Children.MaxSizes[i][Norm0]);
          maxSize[Norm1] = Mathf.Max(maxSize[Norm1], Children.MaxSizes[i][Norm1]);
        }

        minSize[Axis] += TotalSpacing;
        maxSize[Axis] += TotalSpacing;

        if (EnableScrolling) {
          minSize[Axis] = 0.0f;
        }
      }

      public void LayoutPass2(Pass2Data<AttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        float extraLength = Mathf.Max(0, proposedSize[Axis] - minSize[Axis]);
        float denom = maxSize[Axis] - minSize[Axis];
        if (denom == 0) {
          denom = 1;
          extraLength = 0;
        }

        float totalPercent = 0;

        float length = proposedSize[Axis];
        for (int i = 0; i < Children.Length; i++) {
          Vector3 childSize = proposedSize;
          float percent = (Children.MaxSizes[i][Axis] - Children.MinSizes[i][Axis]) / denom;
          totalPercent += percent;
          childSize[Axis] = Children.MinSizes[i][Axis] + extraLength * percent;

          childSize = Vector3.Min(proposedSize, childSize);

          //If we have scrolling enabled, we can give children their maximum desire along the scroll axis
          if (EnableScrolling) {
            childSize[Axis] = Children.MaxSizes[i][Axis];
          }

          Children.ProposedSizes[i] = childSize;
        }
      }

      public void LayoutPass3(Pass3Data<AttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        finalSize = Vector3.zero;

        for (int i = 0; i < Children.Length; i++) {
          finalSize[Axis] += Children.FinalSizes[i][Axis];
          finalSize[Norm0] = Mathf.Max(finalSize[Norm0], Children.FinalSizes[i][Norm0]);
          finalSize[Norm1] = Mathf.Max(finalSize[Norm1], Children.FinalSizes[i][Norm1]);
        }

        finalSize[Axis] += TotalSpacing;

        if (EnableScrolling) {
          TotalContentLength = finalSize[Axis];
          finalSize[Axis] = Mathf.Min(proposedSize[Axis], finalSize[Axis]);
        }
      }

      public void LayoutPass4(Pass4Data<AttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        Vector3 childStart = transform.MinCorner;
        Vector3 childEndSource = transform.MaxCorner;

        TotalScrollLength = Mathf.Max(0, TotalContentLength - (childEndSource - childStart)[Axis]);

        float sizeSign = 1;
        switch (Direction) {
          case StackDirection.LeftToRight:
          case StackDirection.BottomToTop:
          case StackDirection.FrontToBack:
            childStart = transform.MinCorner;
            childEndSource = transform.MaxCorner;
            sizeSign = 1;
            break;
          case StackDirection.RightToLeft:
          case StackDirection.TopToBottom:
          case StackDirection.BackToFront:
            childStart = transform.MaxCorner;
            childEndSource = transform.MinCorner;
            sizeSign = -1;
            break;
        }

        childStart -= transform.LocalPosition;
        childEndSource -= transform.LocalPosition;

        if (EnableScrolling) {
          childStart[Axis] -= sizeSign * ScrollDistance;
        }

        float extraSpace = transform.MaxCorner[Axis] - transform.MinCorner[Axis] - TotalSpacing;
        float totalWeight = 0;
        for (int i = 0; i < Children.Length; i++) {
          extraSpace -= Children.FinalSizes[i][Axis];
          totalWeight += Children.Data[i].FillExtraSpace;
        }

        if (extraSpace < 0) {
          extraSpace = 0;
        }

        if (totalWeight == 0 || EnableScrolling) {
          extraSpace = 0;
          totalWeight = 1;
        }

        for (int i = 0; i < Children.Length; i++) {
          float extraLength = extraSpace * Children.Data[i].FillExtraSpace / totalWeight;

          Vector3 childEnd = childEndSource;
          childEnd[Axis] = childStart[Axis] + sizeSign * (Children.FinalSizes[i][Axis] + extraLength);

          Vector3 childMin = Vector3.Min(childStart, childEnd);
          Vector3 childMax = Vector3.Max(childStart, childEnd);

          Children.Transforms[i] = LayoutTransform.FromLocalCorners(childMin, childMax);

          childStart[Axis] = childEnd[Axis] + SingleSpacing * sizeSign;
        }
      }
    }

    public struct AttachStruct : IAttachStruct, IAttachData<OCLayoutInset.AttachStruct> {
      public OCLayoutInset.AttachStruct InsetData;
      public float FillExtraSpace;

      public void GetAttachStruct(out OCLayoutInset.AttachStruct t) {
        t = InsetData;
      }
    }
  }
}

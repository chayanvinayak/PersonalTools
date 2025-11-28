// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

// Due to Unity being bad at correctly using the FormerlySerializedAs attribute, we are forced
// to keep the X, Y and Z properties around an public.  We mark them with obsolete tags so that
// people don't use them outside of this script, but we *need* to use them from within this
// script, so we disable this warning
#pragma warning disable 0618

using System;
using UnityEngine;
using UnityEngine.Serialization;
using Unity.Burst;
using Unity.Jobs;

namespace OSIG.Tools.Layout {
  using Units;
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Size")]
  public class OCLayoutSize : OCLayoutComponentGeneric<OCLayoutSize.Logic, OCLayoutInset.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutInset.AttachStruct>, OCSizeAttachData> {

    [FormerlySerializedAs("_x")]
    [Obsolete("The X property is deprecated, use Width instead.", error: false)]
    public SizeOverride X;

    [FormerlySerializedAs("_y")]
    [Obsolete("The Y property is deprecated, use Height instead.", error: false)]
    public SizeOverride Y;

    [FormerlySerializedAs("_z")]
    [Obsolete("The Z property is deprecated, use Depth instead.", error: false)]
    public SizeOverride Z;

    public SizeOverride Width {
      get => X;
      set {
        X = value;
        SetDirty();
      }
    }

    public SizeOverride Height {
      get => Y;
      set {
        Y = value;
        SetDirty();
      }
    }

    public SizeOverride Depth {
      get => Z;
      set {
        Z = value;
        SetDirty();
      }
    }

    #region SETTERS

    public void SetWidth(float pixels) {
      SetWidth(pixels.AsPixels());
    }

    public void SetWidth(string value) {
      SetWidth(OCValue.Parse(value));
    }

    public void SetWidth(OCValue value) {
      X.Size = value;

      if (X.Mode == SizeMode.Auto) {
        X.Mode = SizeMode.Override;
      }

      SetDirty();
    }

    public void SetWidthMode(SizeMode mode) {
      X.Mode = mode;
      SetDirty();
    }

    public void SetHeight(float pixels) {
      SetHeight(pixels.AsPixels());
    }

    public void SetHeight(string value) {
      SetHeight(OCValue.Parse(value));
    }

    public void SetHeight(OCValue value) {
      Y.Size = value;

      if (Y.Mode == SizeMode.Auto) {
        Y.Mode = SizeMode.Override;
      }

      SetDirty();
    }

    public void SetHeightMode(SizeMode mode) {
      Y.Mode = mode;
      SetDirty();
    }

    public void SetDepth(float pixels) {
      SetDepth(pixels.AsPixels());
    }

    public void SetDepth(string value) {
      SetDepth(OCValue.Parse(value));
    }

    public void SetDepth(OCValue value) {
      Z.Size = value;

      if (Z.Mode == SizeMode.Auto) {
        Z.Mode = SizeMode.Override;
      }

      SetDirty();
    }

    public void SetDepthMode(SizeMode mode) {
      Z.Mode = mode;
      SetDirty();
    }

    public void SetSize2D(Vector2 pixels) {
      SetWidth(pixels.x);
      SetHeight(pixels.y);
    }

    public void SetSize(Vector3 pixels) {
      SetWidth(pixels.x);
      SetHeight(pixels.y);
      SetDepth(pixels.z);
    }

    public void SetSizeMode(SizeMode mode) {
      X.Mode = Y.Mode = Z.Mode = mode;
      SetDirty();
    }

    #endregion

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

    protected virtual void Reset() {
      RectTransform rt = GetComponent<RectTransform>();
      if (rt != null) {
        X.Mode = SizeMode.Override;
        X.Size = rt.sizeDelta.x.AsMeters().ToPixels(UnitsContext);
        Y.Mode = SizeMode.Override;
        Y.Size = rt.sizeDelta.y.AsMeters().ToPixels(UnitsContext);
        Z.Mode = SizeMode.Auto;
        Z.Size = 0.AsPixels();
      }
    }

    protected override void OnValidate() {
      X.Size = X.Size < 0 ? new OCValue(0.0f, X.Size.Units) : X.Size;
      Y.Size = Y.Size < 0 ? new OCValue(0.0f, Y.Size.Units) : Y.Size;
      Z.Size = Z.Size < 0 ? new OCValue(0.0f, Z.Size.Units) : Z.Size;

      base.OnValidate();
    }

    protected override void OnUpdateLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<OCLayoutInset.AttachStruct> attachLogic) {
      logic.Ctx = UnitsContext;
      logic.X = X;
      logic.Y = Y;
      logic.Z = Z;
    }

    protected Vector3 Constrained(Vector3 vec) {
      var ctx = UnitsContext;

      X.Constrain(ctx, ref vec.x);
      Y.Constrain(ctx, ref vec.y);
      Z.Constrain(ctx, ref vec.z);
      return vec;
    }

    public enum SizeMode {
      Auto,
      Override,
      Min,
      Max
    }

    [Serializable]
    public struct SizeOverride {
      public SizeMode Mode;
      public OCValue Size;

      public void Constrain<T>(T ctx, ref float value) where T : IOCUnitsContext {
        float worldSize = Size.GetMeters(ctx);

        switch (Mode) {
          case SizeMode.Override:
            value = worldSize;
            break;
          case SizeMode.Min:
            value = value < worldSize ? worldSize : value;
            break;
          case SizeMode.Max:
            value = value > worldSize ? worldSize : value;
            break;
        }
      }
    }

    public struct Logic : ILayoutLogic<OCLayoutInset.AttachStruct> {

      public OCLayoutInset.Logic InsetLogic;
      public SizeOverride X;
      public SizeOverride Y;
      public SizeOverride Z;
      public OCUnitsContext.Native Ctx;

      public void LayoutPass1(Pass1Data<OCLayoutInset.AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
        InsetLogic.LayoutPass1(children, out minSize, out maxSize);

        minSize = Constrained(minSize);
        maxSize = Constrained(maxSize);
      }

      public void LayoutPass2(Pass2Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        proposedSize = Constrained(proposedSize);
        InsetLogic.LayoutPass2(children, minSize, maxSize, proposedSize);
      }

      public void LayoutPass3(Pass3Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        InsetLogic.LayoutPass3(children, minSize, maxSize, proposedSize, out finalSize);
        finalSize = Constrained(finalSize);
      }

      public void LayoutPass4(Pass4Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        InsetLogic.LayoutPass4(children, minSize, maxSize, proposedSize, finalSize, ref transform);
      }

      private Vector3 Constrained(Vector3 vec) {
        X.Constrain(Ctx, ref vec.x);
        Y.Constrain(Ctx, ref vec.y);
        Z.Constrain(Ctx, ref vec.z);
        return vec;
      }
    }
  }
}

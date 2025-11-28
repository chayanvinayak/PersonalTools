// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using Unity.Burst;

namespace OSIG.Tools.Layout {
  using Units;
  using Unity.Jobs;
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Inset")]
  public class OCLayoutInset : OCLayoutComponentGeneric<OCLayoutInset.Logic, OCLayoutInset.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutInset.AttachStruct>, OCInsetAttachData> {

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

    public struct Logic : ILayoutLogic<AttachStruct> {

      public void LayoutPass1(Pass1Data<AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
        minSize = maxSize = Vector3.zero;
        for (int i = 0; i < children.Length; i++) {
          minSize = Vector3.Max(minSize, children.MinSizes[i]);
          maxSize = Vector3.Max(maxSize, children.MaxSizes[i]);
        }
      }

      public void LayoutPass2(Pass2Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        for (int i = 0; i < children.Length; i++) {
          children.ProposedSizes[i] = proposedSize;
        }
      }

      public void LayoutPass3(Pass3Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        finalSize = Vector3.zero;
        for (int i = 0; i < children.Length; i++) {
          finalSize = Vector3.Max(finalSize, children.FinalSizes[i]);
        }
      }

      public void LayoutPass4(Pass4Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        for (int i = 0; i < children.Length; i++) {
          children.Transforms[i] = new LayoutTransform() {
            LocalPosition = Vector3.zero,
            MinCorner = transform.MinCorner - transform.LocalPosition,
            MaxCorner = transform.MaxCorner - transform.LocalPosition
          };
        }
      }
    }

    public struct AttachLogic<T> : IAttachLogic<T>
        where T : struct, IAttachStruct, IAttachData<AttachStruct> {

      public void AttachPass1(T data, Vector3 childMinSize, out Vector3 minSize, Vector3 childMaxSize, out Vector3 maxSize) {
        data.GetAttachStruct(out AttachStruct inset);
        Static.Pass1(inset, childMinSize, out minSize, childMaxSize, out maxSize);
      }

      public void AttachPass2(T data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, out Vector3 childProposedSize, Vector3 proposedSize) {
        data.GetAttachStruct(out AttachStruct inset);
        Static.Pass2(inset, childMinSize, minSize, childMaxSize, maxSize, out childProposedSize, proposedSize);
      }

      public void AttachPass3(T data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, out Vector3 finalSize) {
        data.GetAttachStruct(out AttachStruct inset);
        Static.Pass3(inset, childMinSize, minSize, childMaxSize, maxSize, childProposedSize, proposedSize, childFinalSize, out finalSize);
      }

      public void AttachPass4(T data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, Vector3 finalSize, out LayoutTransform childTransform, LayoutTransform transform) {
        data.GetAttachStruct(out AttachStruct inset);
        Static.Pass4(inset, childMinSize, minSize, childMaxSize, maxSize, childProposedSize, proposedSize, childFinalSize, finalSize, out childTransform, transform);
      }

      public static class Static {

        public static void Pass1(AttachStruct data, Vector3 childMinSize, out Vector3 minSize, Vector3 childMaxSize, out Vector3 maxSize) {
          minSize = data.Padding.CalcEnclosingSize(data.Ctx, childMinSize);
          maxSize = data.Padding.CalcEnclosingSize(data.Ctx, childMaxSize);
        }

        public static void Pass2(AttachStruct data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, out Vector3 childProposedSize, Vector3 proposedSize) {
          childProposedSize = data.Padding.CalcProposedSize(data.Ctx, proposedSize, childMinSize, childMaxSize);
        }

        public static void Pass3(AttachStruct data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, out Vector3 finalSize) {
          finalSize = data.Padding.CalcEnclosingSize(data.Ctx, childFinalSize);
        }

        public static void Pass4(AttachStruct data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, Vector3 finalSize, out LayoutTransform childTransform, LayoutTransform transform) {
          data.Padding.ApplyLayout(data.Ctx, ref transform.LocalPosition, ref transform.MinCorner, ref transform.MaxCorner, childFinalSize);
          childTransform = transform;
        }
      }
    }

    public struct AttachStruct : IAttachStruct, IAttachData<AttachStruct> {
      public OCUnitsContext.Native Ctx;
      public OCLayoutPadding Padding;

      public void GetAttachStruct(out AttachStruct t) {
        t = this;
      }
    }
  }
}

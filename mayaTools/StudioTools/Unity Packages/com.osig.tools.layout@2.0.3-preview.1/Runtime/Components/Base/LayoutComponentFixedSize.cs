// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  /// <summary>
  /// You can inherit from this class to create a new layout component with ease.  The FixedSize base
  /// allows you to create types of layouts that have a fixed size and do not resize depending on the
  /// layout of their children or parent.  An example of this kind of layout might be a fixed-size grid.
  /// </summary>
  public abstract class OCLayoutComponentFixedSize : OCLayoutComponentFixedSize<NullAttachStruct, OCNullAttachData> { }

  /// <summary>
  /// This is a more-generic version of OCLayoutComponentFixedSize that allows you to provide your own
  /// attach data to each layout child, which can allow you to control the layout of children on a 
  /// per-child basis.
  /// </summary>
  public abstract class OCLayoutComponentFixedSize<AttachStructT, AttachDataT> : OCLayoutComponentGeneric<AttachStructT, IdentityAttachLogic<AttachStructT>, AttachDataT>
    where AttachStructT : struct, IAttachStruct
    where AttachDataT : OCLayoutAttachData, IAttachData<AttachStructT> {

    /// <summary>
    /// Implement your logic here to decide how large your layout component will be.
    /// </summary>
    public abstract Vector3 GetFixedSize();

    /// <summary>
    /// Implement your logic here to place your layout children relative to yourself.
    /// </summary>
    public abstract void ArrangeChildren(Pass4Data<AttachStructT> children, LayoutTransform transform);

    public sealed override void LayoutPass1(Pass1Data<AttachStructT> Children, out Vector3 minSize, out Vector3 maxSize) {
      minSize = maxSize = GetFixedSize();
    }

    public sealed override void LayoutPass2(Pass2Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      for (int i = 0; i < Children.Length; i++) {
        Children.ProposedSizes[i] = Children.MaxSizes[i];
      }
    }

    public sealed override void LayoutPass3(Pass3Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      finalSize = maxSize;
    }

    public sealed override void LayoutPass4(Pass4Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
      for (int i = 0; i < Children.Length; i++) {
        Children.Transforms[i] = new LayoutTransform() {
          MinCorner = Children.FinalSizes[i] * -0.5f,
          MaxCorner = Children.FinalSizes[i] * 0.5f
        };
      }

      ArrangeChildren(Children, transform);
    }
  }
}

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  /// <summary>
  /// You can inherit from this class to create a new layout component with ease.  The FlexibleSize base
  /// allows you to create types of layouts that have no fixed size, and can simply grow to fill the amount
  /// of space their parent gives them.
  /// 
  /// This component is a specific version of OCLayoutComponentFlexibleSize that has built-in padding for
  /// it's layout children.
  /// </summary>
  public abstract class OCLayoutComponentFlexibleSizeWithPadding : OCLayoutComponentFlexibleSizeWithPadding<OCLayoutInset.AttachStruct, OCInsetAttachData> { }

  /// <summary>
  /// This is a more-generic version of OCLayoutComponentFlexibleSizeWithPadding that allows you to provide your own
  /// attach data to each layout child, which can allow you to control the layout of children on a 
  /// per-child basis.
  /// 
  /// Note that the attach data must also provide Inset attach data in addition to any attach data you
  /// are adding for the padding to work properly.
  /// </summary>
  public abstract class OCLayoutComponentFlexibleSizeWithPadding<AttachStructT, AttachDataT> : OCLayoutComponentGeneric<AttachStructT, OCLayoutInset.AttachLogic<AttachStructT>, AttachDataT>
    where AttachStructT : struct, IAttachStruct, IAttachData<OCLayoutInset.AttachStruct>
    where AttachDataT : OCLayoutAttachData, IAttachData<AttachStructT> {

    public virtual Vector3 GetPreferredSize() {
      return Vector3.zero;
    }

    public abstract void ArrangeChildren(Pass4Data<AttachStructT> children, LayoutTransform transform);

    public override void OnCreateDefaultAttachData(OCLayoutAttachData data) {
      if (data is OCInsetAttachData inset) {
        inset.Set3DAlignment(OCLayoutPadding.Alignment.CenterFill);
      }
    }

    public sealed override void LayoutPass1(Pass1Data<AttachStructT> Children, out Vector3 minSize, out Vector3 maxSize) {
      minSize = Vector3.zero;
      maxSize = GetPreferredSize();
    }

    public sealed override void LayoutPass2(Pass2Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      for (int i = 0; i < Children.Length; i++) {
        Children.ProposedSizes[i] = Children.MaxSizes[i];
      }
    }

    public sealed override void LayoutPass3(Pass3Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      finalSize = proposedSize;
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

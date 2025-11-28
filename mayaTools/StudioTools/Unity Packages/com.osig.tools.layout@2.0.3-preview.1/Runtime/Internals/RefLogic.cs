// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public struct RefLogic<AttachStructT> : ILayoutLogic<AttachStructT>
      where AttachStructT : struct, IAttachStruct {

    public ILayoutLogic<AttachStructT> Ref;

    public void LayoutPass1(Pass1Data<AttachStructT> Children, out Vector3 minSize, out Vector3 maxSize) {
      Ref.LayoutPass1(Children, out minSize, out maxSize);
    }

    public void LayoutPass2(Pass2Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      Ref.LayoutPass2(Children, minSize, maxSize, proposedSize);
    }

    public void LayoutPass3(Pass3Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      Ref.LayoutPass3(Children, minSize, maxSize, proposedSize, out finalSize);
    }

    public void LayoutPass4(Pass4Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
      Ref.LayoutPass4(Children, minSize, maxSize, proposedSize, finalSize, ref transform);
    }
  }

}

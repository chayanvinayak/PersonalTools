// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public struct RefAttachLogic<AttachStructT> : IAttachLogic<AttachStructT>
      where AttachStructT : struct, IAttachStruct {

    public IAttachLogic<AttachStructT> Ref;

    public void AttachPass1(AttachStructT data, Vector3 childMinSize, out Vector3 minSize, Vector3 childMaxSize, out Vector3 maxSize) {
      Ref.AttachPass1(data, childMinSize, out minSize, childMaxSize, out maxSize);
    }

    public void AttachPass2(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, out Vector3 childProposedSize, Vector3 proposedSize) {
      Ref.AttachPass2(data, childMinSize, minSize, childMaxSize, maxSize, out childProposedSize, proposedSize);
    }

    public void AttachPass3(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, out Vector3 finalSize) {
      Ref.AttachPass3(data, childMinSize, minSize, childMaxSize, maxSize, childProposedSize, proposedSize, childFinalSize, out finalSize);
    }

    public void AttachPass4(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, Vector3 finalSize, out LayoutTransform childTransform, LayoutTransform transform) {
      Ref.AttachPass4(data, childMinSize, minSize, childMaxSize, maxSize, childProposedSize, proposedSize, childFinalSize, finalSize, out childTransform, transform);
    }
  }
}

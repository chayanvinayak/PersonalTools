// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {
  using Internals;

  public struct NullAttachStruct : IAttachStruct { }

  public class OCNullAttachData : OCLayoutAttachData, IAttachData<NullAttachStruct> {

    public void GetAttachStruct(out NullAttachStruct t) {
      t = default;
    }
  }

  public struct IdentityAttachLogic<T> : IAttachLogic<T> where T : struct, IAttachStruct {

    public void AttachPass1(T data, Vector3 childMinSize, out Vector3 minSize,
                              Vector3 childMaxSize, out Vector3 maxSize) {
      minSize = childMinSize;
      maxSize = childMaxSize;
    }

    public void AttachPass2(T data, Vector3 childMinSize, Vector3 minSize,
                              Vector3 childMaxSize, Vector3 maxSize,
                          out Vector3 childProposedSize, Vector3 proposedSize) {
      childProposedSize = proposedSize;
    }

    public void AttachPass3(T data, Vector3 childMinSize, Vector3 minSize,
                              Vector3 childMaxSize, Vector3 maxSize,
                              Vector3 childProposedSize, Vector3 proposedSize,
                              Vector3 childFinalSize, out Vector3 finalSize) {
      finalSize = childFinalSize;
    }

    public void AttachPass4(T data, Vector3 childMinSize, Vector3 minSize,
                              Vector3 childMaxSize, Vector3 maxSize,
                              Vector3 childProposedSize, Vector3 proposedSize,
                              Vector3 childFinalSize, Vector3 finalSize,
                          out LayoutTransform childTransform, LayoutTransform transform) {
      childTransform = transform;
    }
  }
}

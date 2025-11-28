// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public interface IAttachLogic<T> where T : struct, IAttachStruct {

    void AttachPass1(T data, Vector3 childMinSize, out Vector3 minSize,
                             Vector3 childMaxSize, out Vector3 maxSize);

    void AttachPass2(T data, Vector3 childMinSize, Vector3 minSize,
                             Vector3 childMaxSize, Vector3 maxSize,
                         out Vector3 childProposedSize, Vector3 proposedSize);

    void AttachPass3(T data, Vector3 childMinSize, Vector3 minSize,
                             Vector3 childMaxSize, Vector3 maxSize,
                             Vector3 childProposedSize, Vector3 proposedSize,
                             Vector3 childFinalSize, out Vector3 finalSize);

    void AttachPass4(T data, Vector3 childMinSize, Vector3 minSize,
                             Vector3 childMaxSize, Vector3 maxSize,
                             Vector3 childProposedSize, Vector3 proposedSize,
                             Vector3 childFinalSize, Vector3 finalSize,
                         out LayoutTransform childTransform, LayoutTransform transform);
  }
}

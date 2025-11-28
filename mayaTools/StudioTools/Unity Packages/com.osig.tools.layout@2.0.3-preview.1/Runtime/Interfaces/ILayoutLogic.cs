// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public interface ILayoutLogic<T> where T : struct, IAttachStruct {

    void LayoutPass1(Pass1Data<T> children, out Vector3 minSize, out Vector3 maxSize);
    void LayoutPass2(Pass2Data<T> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize);
    void LayoutPass3(Pass3Data<T> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize);
    void LayoutPass4(Pass4Data<T> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform);

  }
}

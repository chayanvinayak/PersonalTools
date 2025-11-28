// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.Layout.Internals {

  public interface IAttachData<T> where T : struct, IAttachStruct {

    void GetAttachStruct(out T t);

  }
}

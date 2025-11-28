// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.DataStructures.Inline {

  public interface IInlineStorage<T> {
    int Capacity { get; }
    T this[int index] { get; set; }
  }
}

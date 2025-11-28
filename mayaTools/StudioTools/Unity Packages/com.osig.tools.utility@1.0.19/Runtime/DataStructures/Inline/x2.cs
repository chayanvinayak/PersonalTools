// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Runtime.InteropServices;

namespace OSIG.Tools.DataStructures.Inline {

  /// <summary>
  /// Inline storage for 2 elements
  /// </summary>
  [StructLayout(LayoutKind.Sequential)]
  public struct x2<T> : IInlineStorage<T> {
    private T _t0;
    private T _t1;

    public int Capacity => 2;
    public T this[int index] {
      get {
        switch (index) {
          case 0: return _t0;
          case 1: return _t1;
          default: throw new IndexOutOfRangeException($"Invalid index {index} for storage with capacity {Capacity}");
        }
      }
      set {
        switch (index) {
          case 0: _t0 = value; break;
          case 1: _t1 = value; break;
          default: throw new IndexOutOfRangeException($"Invalid index {index} for storage with capacity {Capacity}");
        }
      }
    }
  }
}

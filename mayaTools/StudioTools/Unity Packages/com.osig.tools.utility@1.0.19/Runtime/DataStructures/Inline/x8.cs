// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Runtime.InteropServices;

namespace OSIG.Tools.DataStructures.Inline {

  /// <summary>
  /// Inline storage for 8 elements
  /// </summary>
  [StructLayout(LayoutKind.Sequential)]
  public struct x8<T> : IInlineStorage<T> {
    private T _t0;
    private T _t1;
    private T _t2;
    private T _t3;
    private T _t4;
    private T _t5;
    private T _t6;
    private T _t7;

    public int Capacity => 8;
    public T this[int index] {
      get {
        switch (index) {
          case 0: return _t0;
          case 1: return _t1;
          case 2: return _t2;
          case 3: return _t3;
          case 4: return _t4;
          case 5: return _t5;
          case 6: return _t6;
          case 7: return _t7;
          default: throw new IndexOutOfRangeException($"Invalid index {index} for storage with capacity {Capacity}");
        }
      }
      set {
        switch (index) {
          case 0: _t0 = value; break;
          case 1: _t1 = value; break;
          case 2: _t2 = value; break;
          case 3: _t3 = value; break;
          case 4: _t4 = value; break;
          case 5: _t5 = value; break;
          case 6: _t6 = value; break;
          case 7: _t7 = value; break;
          default: throw new IndexOutOfRangeException($"Invalid index {index} for storage with capacity {Capacity}");
        }
      }
    }
  }
}

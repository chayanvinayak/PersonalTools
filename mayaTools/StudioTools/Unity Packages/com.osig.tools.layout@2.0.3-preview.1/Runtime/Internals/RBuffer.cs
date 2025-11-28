// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using Unity.Collections.LowLevel.Unsafe;

namespace OSIG.Tools.Layout.Internals {

  /// <summary>
  /// A read-only buffer that is used during layout logic operations.  The buffer provides
  /// an efficient and burst-compatible way to access children data.  This buffer is read
  /// only, which prevents logic from accidentally modifying data during an incorrect pass.
  /// 
  /// Note that this buffer does perform bounds checking in the editor, but all bounds checks
  /// are removed in builds!
  /// </summary>
  public struct RBuffer<T> where T : struct {

    private unsafe void* _ptr;
#if UNITY_EDITOR
    private int _length;
#endif

    internal unsafe RBuffer(void* ptr, int length) {
#if UNITY_EDITOR
      if (ptr == null && length != 0) {
        throw new ArgumentNullException(nameof(ptr), "Data pointer cannot be null.");
      }
#endif

      _ptr = ptr;

#if UNITY_EDITOR
      _length = length;
#endif
    }

    public T this[int index] {
      get {
#if UNITY_EDITOR
        if (index < 0 || index >= _length) {
          throw new IndexOutOfRangeException();
        }
#endif
        unsafe {
          return UnsafeUtility.ReadArrayElement<T>(_ptr, index);
        }
      }
    }
  }
}

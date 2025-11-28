// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using Unity.Collections.LowLevel.Unsafe;

namespace OSIG.Tools.Layout.Internals {

  /// <summary>
  /// A read/write buffer that is used during layout logic operations.  The buffer provides
  /// an efficient and burst-compatible way to access and write children data.  This buffer 
  /// is writable, which means that you are allowed to modify its contents.
  /// 
  /// Note that this buffer does perform bounds checking in the editor, but all bounds checks
  /// are removed in builds!
  /// </summary>
  public struct RWBuffer<T> where T : struct {

    private unsafe void* _ptr;
#if UNITY_EDITOR
    private int _length;
#endif

    internal unsafe RWBuffer(void* ptr, int length) {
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
      set {
#if UNITY_EDITOR
        if (index < 0 || index >= _length) {
          throw new IndexOutOfRangeException();
        }
#endif
        unsafe {
          UnsafeUtility.WriteArrayElement(_ptr, index, value);
        }
      }
    }

    public static implicit operator RBuffer<T>(RWBuffer<T> rwbuffer) {
      unsafe {
        int length = 0;
#if UNITY_EDITOR
        length = rwbuffer._length;
#endif
        return new RBuffer<T>(rwbuffer._ptr, length);
      }
    }
  }
}

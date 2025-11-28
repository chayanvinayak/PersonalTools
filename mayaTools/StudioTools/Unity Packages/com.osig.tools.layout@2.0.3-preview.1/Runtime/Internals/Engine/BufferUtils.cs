// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using Unity.Collections;
using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

namespace OSIG.Tools.Layout.Engine {

  internal static unsafe class BufferUtils {

    internal static void* DoubleCapacity(void* originalArray, int elementSize, ref int capacity, Allocator allocator) {
      var newArray = Malloc(elementSize * capacity * 2, 4, allocator);
      MemCpy(newArray, originalArray, capacity * elementSize);
      capacity *= 2;
      Free(originalArray, allocator);
      return newArray;
    }

    internal static void DoubleCapacity<T>(ref NativeArray<T> array) where T : struct {
      var newArray = new NativeArray<T>(array.Length * 2, Allocator.TempJob);

      array.CopyTo(newArray);
      array.Dispose();

      array = newArray;
    }
  }
}

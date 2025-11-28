// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using Unity.Collections;

namespace OSIG.Tools.Layout.Engine {
  using Internals;
  using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

  internal unsafe struct ComponentBuffer {
    public LayoutData** Buffer;
    public int Length;
    public int Capacity;

    public ComponentBuffer(int capacity) {
      Capacity = capacity;
      Length = 0;
      Buffer = (LayoutData**)Malloc(sizeof(void*) * Capacity, 4, Allocator.TempJob);
    }

    public void Add(LayoutData* data) {
      if (Length == Capacity) {
        Buffer = (LayoutData**)BufferUtils.DoubleCapacity(Buffer, sizeof(void*), ref Capacity, Allocator.TempJob);
      }

      Buffer[Length] = data;
      Length++;
    }

    public LayoutData* this[int index] {
      get => Buffer[index];
      set => Buffer[index] = value;
    }
  }
}

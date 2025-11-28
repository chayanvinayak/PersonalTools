// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using Unity.Collections;

namespace OSIG.Tools.Layout.Engine {
  using Internals;
  using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

  public struct LayoutEngineData {
    internal unsafe LayoutData* RootDataPtr;

    // The LayoutData struct stores data about the *children* of the layout component.  Therefore to 
    // access your own layout data, you need a pointer to your parent.  Since the root doesn't have
    // a parent, we allocate a 'mock' LayoutData struct to act as its parent during the layout process
    internal unsafe LayoutData* MockDataPtr;

    internal unsafe int ChunkCount;
    internal unsafe int ChunkCapacity;
    internal unsafe Chunk* Chunks;

    internal int TypeCount;
    internal unsafe ComponentBuffer* AccumulationBuffers;

    internal int CurrChunkIndex;
    internal unsafe Chunk* CurrChunkPtr {
      get {
#if UNITY_EDITOR
        if (CurrChunkIndex < 0 || CurrChunkIndex >= ChunkCount || CurrChunkIndex >= ChunkCapacity) {
          throw new IndexOutOfRangeException($"Tried to access chunk index {CurrChunkIndex} but chunk count was {ChunkCount} and chunk capacity was {ChunkCapacity}.");
        }
#endif
        return Chunks + CurrChunkIndex;
      }
    }

    internal LayoutPassIndex CurrPass;

    internal float Time;
    internal int Frame;

    internal unsafe LayoutEngineData(LayoutData* root) {
      unsafe {
        RootDataPtr = root;
        MockDataPtr = LayoutData.Create<NullLogic, NullAttachStruct, IdentityAttachLogic<NullAttachStruct>>(null);
        MockDataPtr->SetChildCount(1);

        ChunkCount = 0;
        ChunkCapacity = 128;
        Chunks = (Chunk*)Malloc(SizeOf<Chunk>() * ChunkCapacity,
                                AlignOf<Chunk>(),
                                Allocator.TempJob);

        TypeCount = ComponentMetadata.TypeCount;
        AccumulationBuffers = (ComponentBuffer*)Malloc(SizeOf<ComponentBuffer>() * TypeCount,
                                                       AlignOf<ComponentBuffer>(),
                                                       Allocator.TempJob);
        for (int i = 0; i < TypeCount; i++) {
          AccumulationBuffers[i] = new ComponentBuffer(128);
        }

        CurrChunkIndex = 0;
        CurrPass = 0;

        Time = UnityEngine.Time.time;
        Frame = UnityEngine.Time.frameCount;
      }
    }

    public void Dispose() {
      unsafe {
        LayoutData.Destroy(ref MockDataPtr);

        for (int i = 0; i < ChunkCount; i++) {
          Free(Chunks[i].Buffer.Buffer, Allocator.TempJob);
        }
        Free(Chunks, Allocator.TempJob);

        for (int i = 0; i < TypeCount; i++) {
          Free(AccumulationBuffers[i].Buffer, Allocator.TempJob);
        }
        Free(AccumulationBuffers, Allocator.TempJob);

        RootDataPtr = null;
        MockDataPtr = null;
        Chunks = null;
        AccumulationBuffers = null;
      }
    }

    internal unsafe bool VisitComponent(LayoutData* component) {
      if (component->TypeIndex == Chunks[CurrChunkIndex].TypeIndex) {
        Chunks[CurrChunkIndex].Buffer.Add(component);
        return true;
      } else {
        AccumulateComponent(component);
        return false;
      }
    }

    internal unsafe void AccumulateComponent(LayoutData* component) {
      AccumulationBuffers[component->TypeIndex].Add(component);
    }

    internal unsafe bool TryBuildChunk() {
      int chunkTypeIndex = -1;
      int chunkLength = 0;
      for (int i = 0; i < TypeCount; i++) {
        if (AccumulationBuffers[i].Length > chunkLength) {
          chunkTypeIndex = i;
          chunkLength = AccumulationBuffers[i].Length;
        }
      }

      if (chunkTypeIndex == -1) {
        return false;
      }

      Chunk chunk = new Chunk(chunkTypeIndex, Mathf.Max(32, chunkLength * 2));

      MemCpy(chunk.Buffer.Buffer, AccumulationBuffers[chunkTypeIndex].Buffer, chunkLength * sizeof(void*));
      chunk.Buffer.Length = chunkLength;
      AccumulationBuffers[chunkTypeIndex].Length = 0;

      if (ChunkCount == ChunkCapacity) {
        Chunks = (Chunk*)BufferUtils.DoubleCapacity(Chunks, SizeOf<Chunk>(), ref ChunkCapacity, Allocator.TempJob);
      }
      Chunks[ChunkCount++] = chunk;

      return true;
    }

    private struct NullLogic : ILayoutLogic<NullAttachStruct> {
      public void LayoutPass1(Pass1Data<NullAttachStruct> Children, out Vector3 minSize, out Vector3 maxSize) {
        throw new InvalidOperationException();
      }
      public void LayoutPass2(Pass2Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        throw new InvalidOperationException();
      }
      public void LayoutPass3(Pass3Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        throw new InvalidOperationException();
      }
      public void LayoutPass4(Pass4Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        throw new InvalidOperationException();
      }
    }
  }
}

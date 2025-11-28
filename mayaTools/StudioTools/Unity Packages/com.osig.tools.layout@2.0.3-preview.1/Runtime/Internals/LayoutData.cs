// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

namespace OSIG.Tools.Layout.Internals {

  /// <summary>
  /// This struct represents the data required for the layout algorithm.  It stores native
  /// buffers for logic data, attach data, attach logic, and all layout intermediates like
  /// min size / proposed size / etc...
  /// 
  /// For cache efficiency, components store the attach data and intermediate data of their
  /// *children* instead of their own.  This is possible because the attach data will be the 
  /// same for all children of a given component.  This has the implication that if you want
  /// to access the attach data or intermediate data of yourself, you need a pointer to your
  /// parent.  This pointer is represented by the Parent property.
  /// 
  /// For further cache efficiency, direct intermediate data and attach intermediate data are
  /// stored in a packed array.  For example, the ChildrenMinSizes property is a pointer to
  /// a chunk of memory that stores all of the min sizes of all children, followed by all
  /// attach min sizes of all children.  This increases cache efficiency as well as decreasing
  /// the size of the LayoutData struct 
  /// 
  /// This struct is safe to be used in jobs, as well as with the burst compiler.
  /// </summary>
  [Serializable]
  internal unsafe struct LayoutData {

    public readonly int TypeIndex;
    public readonly int AttachSize;
    public readonly int AttachAlign;

    public void* LogicPtr;
    public void* AttachLogicPtr;

    public int ChildrenCount;

    public bool NeedsRebuild;

    public LayoutData** Children;
    public void* AttachStructs;

    //Direct data and attach data are stored right next to each other in the same array
    //Data of the direct component is stored first, attach data is stored after
    public Vector3* ChildrenMinSizes;
    public Vector3* ChildrenMaxSizes;
    public Vector3* ChildrenProposedSizes;
    public Vector3* ChildrenFinalSizes;
    public LayoutTransform* ChildrenTransforms;

    public Vector3* PrevChildrenProposedSize;
    public LayoutTransform* PrevChildrenTransforms;

    public Vector3* ChildrenAttachMinSizes => ChildrenMinSizes + ChildrenCount;
    public Vector3* ChildrenAttachMaxSizes => ChildrenMaxSizes + ChildrenCount;
    public Vector3* ChildrenAttachProposedSizes => ChildrenProposedSizes + ChildrenCount;
    public Vector3* ChildrenAttachFinalSizes => ChildrenFinalSizes + ChildrenCount;
    public LayoutTransform* ChildrenAttachTransforms => ChildrenTransforms + ChildrenCount;

    public LayoutData* Parent;
    public int IndexInParent;

    public bool IsCreated => LogicPtr != null;

    public RBuffer<T> GetAttachPtr<T>() where T : struct, IAttachStruct {
      return new RBuffer<T>(AttachStructs, ChildrenCount);
    }

    public Vector3* MinSize => Parent->ChildrenMinSizes + IndexInParent;
    public Vector3* MaxSize => Parent->ChildrenMaxSizes + IndexInParent;
    public Vector3* ProposedSize => Parent->ChildrenProposedSizes + IndexInParent;
    public Vector3* FinalSize => Parent->ChildrenFinalSizes + IndexInParent;
    public LayoutTransform* Transform => Parent->ChildrenTransforms + IndexInParent;
    public Vector3* PrevProposedSize => Parent->PrevChildrenProposedSize + IndexInParent;
    public LayoutTransform* PrevTransform => Parent->PrevChildrenTransforms + IndexInParent;

    public Vector3* AttachMinSize => Parent->ChildrenMinSizes + Parent->ChildrenCount + IndexInParent;
    public Vector3* AttachMaxSize => Parent->ChildrenMaxSizes + Parent->ChildrenCount + IndexInParent;
    public Vector3* AttachProposedSize => Parent->ChildrenProposedSizes + Parent->ChildrenCount + IndexInParent;
    public Vector3* AttachFinalSize => Parent->ChildrenFinalSizes + Parent->ChildrenCount + IndexInParent;
    public LayoutTransform* AttachTransform => Parent->ChildrenTransforms + Parent->ChildrenCount + IndexInParent;

    public RWBuffer<Vector3> ChildrenMinSizesPtr => new RWBuffer<Vector3>(ChildrenMinSizes + ChildrenCount, ChildrenCount);
    public RWBuffer<Vector3> ChildrenMaxSizesPtr => new RWBuffer<Vector3>(ChildrenMaxSizes + ChildrenCount, ChildrenCount);
    public RWBuffer<Vector3> ChildrenProposedSizesPtr => new RWBuffer<Vector3>(ChildrenProposedSizes + ChildrenCount, ChildrenCount);
    public RWBuffer<Vector3> ChildrenFinalSizesPtr => new RWBuffer<Vector3>(ChildrenFinalSizes + ChildrenCount, ChildrenCount);
    public RWBuffer<LayoutTransform> ChildrenTransformsPtr => new RWBuffer<LayoutTransform>(ChildrenTransforms + ChildrenCount, ChildrenCount);

    private LayoutData(int typeIndex, int attachSize, int attachAlign, void* logicPtr, void* attachLogicPtr) {
      TypeIndex = typeIndex;
      AttachSize = attachSize;
      AttachAlign = attachAlign;

      LogicPtr = logicPtr;
      AttachLogicPtr = attachLogicPtr;

      ChildrenCount = 0;
      NeedsRebuild = true;

      Children = null;
      AttachStructs = null;

      ChildrenMinSizes = null;
      ChildrenMaxSizes = null;
      ChildrenProposedSizes = null;
      ChildrenFinalSizes = null;
      ChildrenTransforms = null;

      PrevChildrenProposedSize = null;
      PrevChildrenTransforms = null;
      Parent = null;

      IndexInParent = 0;
    }

    public static LayoutData* Create<LogicT, AttachStructT, AttachLogicT>(OCLayoutComponentBase target)
        where LogicT : struct, ILayoutLogic<AttachStructT>
        where AttachStructT : struct, IAttachStruct
        where AttachLogicT : struct, IAttachLogic<AttachStructT> {

      var data = (LayoutData*)Malloc(SizeOf<LayoutData>(), AlignOf<LayoutData>(), Allocator.Persistent);

      int logicSize = SizeOf<LogicT>();
      var logicPtr = Malloc(logicSize, AlignOf<LogicT>(), Allocator.Persistent);
      MemClear(logicPtr, logicSize);

      int attachLogicSize = SizeOf<AttachLogicT>();
      var attachLogicPtr = Malloc(attachLogicSize, AlignOf<AttachLogicT>(), Allocator.Persistent);
      MemClear(attachLogicPtr, attachLogicSize);

      int typeIndex;
      if (target == null) {
        typeIndex = 0;
      } else {
        typeIndex = ComponentMetadata.GetMetadata(target).Index;
      }

      *data = new LayoutData(typeIndex, SizeOf<AttachStructT>(), AlignOf<AttachStructT>(), logicPtr, attachLogicPtr);

      return data;
    }

    public static void Destroy(ref LayoutData* data) {
      if (data == null) {
        throw new ArgumentNullException(nameof(data), "Cannot destroy a null LayoutData.");
      }

      if (!data->IsCreated) {
        throw new ArgumentException("Cannot destroy LayoutData because it has already been destroyed.");
      }

      data->Dispose();
      Free(data, Allocator.Persistent);
      data = null;
    }

    private void Dispose() {
      ChildrenCount = 0;

      Parent = null;
      IndexInParent = 0;

      FreeAll();

      if (LogicPtr != null) Free(LogicPtr, Allocator.Persistent);
      LogicPtr = null;
    }

    public void SetChildCount(int newChildCount) {
      if (newChildCount == ChildrenCount) {
        return;
      }

      ChildrenCount = newChildCount;

      FreeAll();
      AllocAll();
    }

    private void AllocAll() {
      //It's ok to leave ptrs as null if children are at zero
      if (ChildrenCount == 0) {
        return;
      }

      Children = (LayoutData**)Malloc(ChildrenCount * sizeof(LayoutData*), 4, Allocator.Persistent);
      AttachStructs = Malloc(ChildrenCount * AttachSize, AttachAlign, Allocator.Persistent);
      ChildrenMinSizes = (Vector3*)MallocN<Vector3>(2);
      ChildrenMaxSizes = (Vector3*)MallocN<Vector3>(2);
      ChildrenProposedSizes = (Vector3*)MallocN<Vector3>(2);
      ChildrenFinalSizes = (Vector3*)MallocN<Vector3>(2);
      ChildrenTransforms = (LayoutTransform*)MallocN<LayoutTransform>(2);
      PrevChildrenProposedSize = (Vector3*)MallocN<Vector3>(1);
      PrevChildrenTransforms = (LayoutTransform*)MallocN<LayoutTransform>(1);
    }

    private void FreeAll() {
      void Free(void* ptr) {
        if (ptr != null) {
          UnsafeUtility.Free(ptr, Allocator.Persistent);
        }
      }

      Free(Children);
      Free(AttachStructs);
      Free(ChildrenMinSizes);
      Free(ChildrenMaxSizes);
      Free(ChildrenProposedSizes);
      Free(ChildrenFinalSizes);
      Free(ChildrenTransforms);
      Free(PrevChildrenProposedSize);
      Free(PrevChildrenTransforms);

      Children = null;
      AttachStructs = null;
      ChildrenMinSizes = null;
      ChildrenMaxSizes = null;
      ChildrenProposedSizes = null;
      ChildrenFinalSizes = null;
      ChildrenTransforms = null;
      PrevChildrenProposedSize = null;
      PrevChildrenTransforms = null;
    }

    private void* MallocN<T>(int mult) where T : struct {
      var size = mult * ChildrenCount * SizeOf<T>();
      void* ptr = Malloc(size, AlignOf<T>(), Allocator.Persistent);
      MemClear(ptr, size);

      return ptr;
    }

    public bool Validate() {
      bool CheckNull(void* ptr, string name) {
        if (ptr == null) {
          Debug.LogError($"{name} was null.");
          return true;
        } else {
          return false;
        }
      }

      if (ChildrenCount < 0) {
        Debug.LogError($"{nameof(ChildrenCount)} was {ChildrenCount}.");
        return false;
      }

      if (ChildrenCount != 0) {
        if (CheckNull(Children, nameof(Children))) return false;
        if (CheckNull(AttachStructs, nameof(AttachStructs))) return false;
        if (CheckNull(ChildrenMinSizes, nameof(ChildrenMinSizes))) return false;
        if (CheckNull(ChildrenMaxSizes, nameof(ChildrenMaxSizes))) return false;
        if (CheckNull(ChildrenProposedSizes, nameof(ChildrenProposedSizes))) return false;
        if (CheckNull(ChildrenFinalSizes, nameof(ChildrenFinalSizes))) return false;
        if (CheckNull(ChildrenTransforms, nameof(ChildrenTransforms))) return false;
        if (CheckNull(PrevChildrenProposedSize, nameof(PrevChildrenProposedSize))) return false;
        if (CheckNull(PrevChildrenTransforms, nameof(PrevChildrenTransforms))) return false;

        for (int i = 0; i < ChildrenCount; i++) {
          LayoutData* child = Children[i];
          if (child == null) {
            Debug.LogError($"The child pointer at index {i} was null.");
            return false;
          }
        }
      }

      if (CheckNull(LogicPtr, nameof(LogicPtr))) return false;
      if (CheckNull(AttachLogicPtr, nameof(AttachLogicPtr))) return false;
      if (CheckNull(Parent, nameof(Parent))) return false;

      if (IndexInParent < 0 || IndexInParent >= Parent->ChildrenCount) {
        Debug.LogError($"Index was {IndexInParent} but parent count is {Parent->ChildrenCount}.");
      }

      return true;
    }
  }
}

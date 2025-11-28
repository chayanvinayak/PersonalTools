// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEngine.Profiling;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Layout {
  using Internals;
  using Engine;
  using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

  public abstract class OCLayoutComponentGeneric<LogicT, AttachStructT, AttachLogicT, AttachDataT> : OCLayoutComponentBase
    where LogicT : struct, ILayoutLogic<AttachStructT>
    where AttachStructT : struct, IAttachStruct
    where AttachLogicT : struct, IAttachLogic<AttachStructT>
    where AttachDataT : OCLayoutAttachData, IAttachData<AttachStructT> {

    #region PUBLIC API

    public SliceView<AttachDataT> AttachChildren {
      get {
        return new SliceView<AttachDataT>(CachedChildrenAttachData, ChildrenCount);
      }
    }

    public override void OnUnitsContextDirtied() {
      base.OnUnitsContextDirtied();

      SetDirty();
    }

    /// <summary>
    /// Marks the layout component as having changed, notifying to the layout system
    /// that any layout using the attach data will need to be recalculated.  You should
    /// call this after making any changes to the properties of the layout component
    /// that could invalidate its layout, or the layout of any of its children.
    /// 
    /// IMPORTANT: You must always call SetDirty AFTER making the change to the
    /// component, not before.
    /// </summary>
    public sealed override void SetDirty() {
      if (!HasBeenEnabled) {
        return;
      }

      //If we are currently in the middle of a layout cycle, we wait until it is finished
      //before we apply the SetDirty action.
      if (OCLayoutSingletonDriver.IsPerformingLayoutUpdate) {
        OCLayoutSingletonDriver.QueueComponentForPostLayoutDirtying(this);
        return;
      }

#if OSIG_LAYOUT_ENABLE_DIRTY_LOGGING
      Debug.Log($"Layout Component was dirtied.", this);
#endif

      MarkAllAncestorsNeedRebuild();

      unsafe {
        if (DataPtr != null) {
          OnUpdateLogic(ref _cachedLogicInstance, ref _cachedAttachLogicInstance);

          CopyStructureToPtr(ref _cachedLogicInstance, DataPtr->LogicPtr);
          CopyStructureToPtr(ref _cachedAttachLogicInstance, DataPtr->AttachLogicPtr);
        }
      }

#if UNITY_EDITOR
      if (!Application.isPlaying) {
        UnityEditor.EditorUtility.SetDirty(this);
      }
#endif
    }

    public override LayoutRoutineDelegate GetLayoutRoutine() {
      return GetNonBurstLayoutRoutine();
    }

    #endregion

    #region PROTECTED API

    protected LogicT LogicInstance {
      get {
        return _cachedLogicInstance;
      }
      set {
        SetDirty();
        _cachedLogicInstance = value;
        unsafe {
          if (DataPtr != null) {
            CopyStructureToPtr(ref _cachedLogicInstance, DataPtr->LogicPtr);
          }
        }
      }
    }

    protected AttachLogicT AttachLogicInstance {
      get {
        return _cachedAttachLogicInstance;
      }
      set {
        SetDirty();
        _cachedAttachLogicInstance = value;
        unsafe {
          if (DataPtr != null) {
            CopyStructureToPtr(ref _cachedAttachLogicInstance, DataPtr->AttachLogicPtr);
          }
        }
      }
    }

    protected internal override void OnLayoutUpdate() {
      base.OnLayoutUpdate();

      unsafe {
        CopyPtrToStructure(DataPtr->LogicPtr, out _cachedLogicInstance);
        CopyPtrToStructure(DataPtr->AttachLogicPtr, out _cachedAttachLogicInstance);
      }
    }

    protected virtual void OnCreateLogic(ref LogicT logic, ref AttachLogicT attachLogic) { }
    protected virtual void OnUpdateLogic(ref LogicT logic, ref AttachLogicT attachLogic) { }
    protected virtual void OnDestroyLogic(ref LogicT logic, ref AttachLogicT attachLogic) { }

    protected override void OnValidate() {
      base.OnValidate();

      SetDirty();
    }

    protected override void OnTransformChildrenChanged() {
      base.OnTransformChildrenChanged();

      unsafe {
        if (DataPtr != null) {
          DataPtr->SetChildCount(ChildrenCount);

          AttachStructT attach;
          for (int i = 0; i < ChildrenCount; i++) {
            if (ChildrenArray[i] == null) {
              continue;
            }

            if (ChildrenArray[i].DataPtr == null) {
              ChildrenArray[i].CreateLayoutData();
            }

            ChildrenArray[i].MarkAllAncestorsNeedRebuild();

            DataPtr->Children[i] = ChildrenArray[i].DataPtr;
            ChildrenArray[i].DataPtr->Parent = DataPtr;
            ChildrenArray[i].DataPtr->IndexInParent = i;

            if (CachedChildrenAttachData[i] == null) {
              continue;
            }

            CachedChildrenAttachData[i].GetAttachStruct(out attach);
            WriteArrayElement(DataPtr->AttachStructs, i, attach);
          }
        }
      }
    }

    protected static void LayoutRoutine(LayoutRoutineArgs args) {
      unsafe {
        if (args.Data == null) {
          return;
        }

        switch (args.Data->CurrPass) {
          case LayoutPassIndex.Pass1:
            LayoutEnginePasses<LogicT, AttachStructT, AttachLogicT>.Pass1(args.Data);
            break;
          case LayoutPassIndex.Pass2:
            LayoutEnginePasses<LogicT, AttachStructT, AttachLogicT>.Pass2(args.Data);
            break;
          case LayoutPassIndex.Pass3:
            LayoutEnginePasses<LogicT, AttachStructT, AttachLogicT>.Pass3(args.Data);
            break;
          case LayoutPassIndex.Pass4:
            LayoutEnginePasses<LogicT, AttachStructT, AttachLogicT>.Pass4(args.Data);
            break;
        }
      }
    }

    #endregion

    #region IMPLEMENTATION

    internal AttachDataT[] CachedChildrenAttachData = new AttachDataT[16];

    [NonSerialized]
    private bool _currentlyRebuildingChildrenArray = false;

    private LogicT _cachedLogicInstance = default;
    private AttachLogicT _cachedAttachLogicInstance = default;

    internal sealed override LayoutRoutineDelegate GetNonBurstLayoutRoutine() {
      return LayoutRoutine;
    }

    internal sealed override void UpdateAttachData(OCLayoutAttachData data) {
      if (!(data is AttachDataT attach)) {
        return;
      }

      unsafe {
        if (DataPtr == null) {
          return;
        }

        int index = -1;
        for (int i = 0; i < ChildrenCount; i++) {
          if (CachedChildrenAttachData[i] == data) {
            index = i;
            break;
          }
        }

        if (index == -1) {
          return;
        }

        attach.GetAttachStruct(out AttachStructT attachStruct);
        WriteArrayElement(DataPtr->AttachStructs, index, attachStruct);
      }
    }

    internal sealed override void CreateLayoutData() {
      unsafe {
        DataPtr = LayoutData.Create<LogicT, AttachStructT, AttachLogicT>(this);

        OnCreateLogic(ref _cachedLogicInstance, ref _cachedAttachLogicInstance);

        CopyStructureToPtr(ref _cachedLogicInstance, DataPtr->LogicPtr);
        CopyStructureToPtr(ref _cachedAttachLogicInstance, DataPtr->AttachLogicPtr);
      }
    }

    internal sealed override void DestroyLayoutData() {
      unsafe {
        if (DataPtr == null) {
          return;
        }

        CopyPtrToStructure(DataPtr->LogicPtr, out _cachedLogicInstance);
        CopyPtrToStructure(DataPtr->AttachLogicPtr, out _cachedAttachLogicInstance);

        OnDestroyLogic(ref _cachedLogicInstance, ref _cachedAttachLogicInstance);

        _cachedLogicInstance = default;
        _cachedAttachLogicInstance = default;

        LayoutData.Destroy(ref DataPtr);
      }
    }

    private protected sealed override void RebuildChildrenArray() {
      base.RebuildChildrenArray();

      // This method contains logic that can cause additional Unity callbacks to 
      // be dispatched.  This can sometimes result in EnsureChildrenAreUpToDate 
      // being called from within itself, sometimes causing infinite loops but
      // usually just causing incorrect behavior.  If we detect we are already inside
      // the method, just do nothing, the outermost method will handle things 
      // correctly
      if (_currentlyRebuildingChildrenArray) {
        return;
      }
      _currentlyRebuildingChildrenArray = true;

      Profiler.BeginSample("Rebuild Attach Components List");
      try {
        int count = 0;

        if (ChildrenCount > CachedChildrenAttachData.Length) {
          CachedChildrenAttachData = new AttachDataT[ChildrenCount * 2];
        }

        for (int i = 0; i < ChildrenCount; i++) {
          var child = ChildrenArray[i];

          AttachDataT component = GetComponentNoAlloc<AttachDataT>(child);
          if (component == null || component.GetType() != typeof(AttachDataT)) {
            OCLayoutAttachData prevAttach = GetComponentNoAlloc<OCLayoutAttachData>(child);
            bool hasPrevAttach = prevAttach != null;

            foreach (var other in child.GetComponents<OCLayoutAttachData>()) {
#if UNITY_EDITOR
              if (Application.isEditor) {
                Undo.DestroyObjectImmediate(other);
              } else
#endif
                            {
                DestroyImmediate(other);
              }
            }

#if UNITY_EDITOR
            if (Application.isEditor) {
              component = Undo.AddComponent<AttachDataT>(child.gameObject);
            } else
#endif
                        {
              component = child.gameObject.AddComponent<AttachDataT>();
            }

            if (hasPrevAttach) {
              prevAttach.CopyTo(component);
            } else {
              Children[i].OnCreateDefaultAttachData(component);
            }
          }

          CachedChildrenAttachData[count++] = component;
        }

        Assert.AreEqual(ChildrenCount, count);
      } finally {
        Profiler.EndSample();
        _currentlyRebuildingChildrenArray = false;
      }
    }
    #endregion
  }

  public abstract class OCLayoutComponentGeneric<AttachStructT, AttachLogicT, AttachDataT> : OCLayoutComponentGeneric<RefLogic<AttachStructT>, AttachStructT, AttachLogicT, AttachDataT>, ILayoutLogic<AttachStructT>
    where AttachStructT : struct, IAttachStruct
    where AttachLogicT : struct, IAttachLogic<AttachStructT>
    where AttachDataT : OCLayoutAttachData, IAttachData<AttachStructT> {

    // Seal the layout pass method to prevent burst overrides
    public sealed override LayoutRoutineDelegate GetLayoutRoutine() {
      return base.GetLayoutRoutine();
    }

    public abstract void LayoutPass1(Pass1Data<AttachStructT> Children, out Vector3 minSize, out Vector3 maxSize);
    public abstract void LayoutPass2(Pass2Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize);
    public abstract void LayoutPass3(Pass3Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize);
    public abstract void LayoutPass4(Pass4Data<AttachStructT> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform);

    protected override void OnCreateLogic(ref RefLogic<AttachStructT> logic, ref AttachLogicT attachLogic) {
      logic.Ref = this;
    }
  }

  public abstract class OCLayoutComponentGeneric<AttachStructT, AttachDataT> : OCLayoutComponentGeneric<AttachStructT, RefAttachLogic<AttachStructT>, AttachDataT>, IAttachLogic<AttachStructT>
    where AttachStructT : struct, IAttachStruct
    where AttachDataT : OCLayoutAttachData, IAttachData<AttachStructT> {

    public abstract void AttachPass1(AttachStructT data, Vector3 childMinSize, out Vector3 minSize, Vector3 childMaxSize, out Vector3 maxSize);
    public abstract void AttachPass2(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, out Vector3 childProposedSize, Vector3 proposedSize);
    public abstract void AttachPass3(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, out Vector3 finalSize);
    public abstract void AttachPass4(AttachStructT data, Vector3 childMinSize, Vector3 minSize, Vector3 childMaxSize, Vector3 maxSize, Vector3 childProposedSize, Vector3 proposedSize, Vector3 childFinalSize, Vector3 finalSize, out LayoutTransform childTransform, LayoutTransform transform);

    protected override void OnCreateLogic(ref RefLogic<AttachStructT> logic, ref RefAttachLogic<AttachStructT> attachLogic) {
      base.OnCreateLogic(ref logic, ref attachLogic);

      attachLogic.Ref = this;
    }
  }
}

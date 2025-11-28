// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEngine.Profiling;
#if UNITY_EDITOR
using UnityEditor;
#endif
#if STATE_MACHINE_PRESENT_WITH_VARIANT_SUPPRESSION
using OSIG.Tools.StateMachines;
#endif

namespace OSIG.Tools.Layout {
  using Internals;
  using Engine;
  using Units;

  [ExecuteAlways]
  [DisallowMultipleComponent]
#if STATE_MACHINE_PRESENT_WITH_VARIANT_SUPPRESSION
  [SuppressVariantAnimation(typeof(Transform), "m_LocalPosition.x")]
  [SuppressVariantAnimation(typeof(Transform), "m_LocalPosition.y")]
  [SuppressVariantAnimation(typeof(Transform), "m_LocalPosition.z")]
  [SuppressVariantAnimation(typeof(RectTransform), "m_AnchoredPosition.x")]
  [SuppressVariantAnimation(typeof(RectTransform), "m_AnchoredPosition.y")]
  [SuppressVariantAnimation(typeof(RectTransform), "m_SizeDelta.x")]
  [SuppressVariantAnimation(typeof(RectTransform), "m_SizeDelta.y")]
#endif
  public abstract class OCLayoutComponentBase : MonoBehaviour, IOCLayoutComponent, IOCUnitsContextCache {

    #region PUBLIC API

    public Vector3 CurrentSize {
      get {
        return CurrentMax - CurrentMin;
      }
    }

    /// <summary>
    /// The current position of the layout component, relative to the position of its parent layout component
    /// </summary>
    public Vector3 CurrentPosition { get; protected set; }

    /// <summary>
    /// The current min extent of this layout components bounds, relative to its position
    /// </summary>
    public Vector3 CurrentMin { get; protected set; }

    /// <summary>
    /// The current max extent of this layout components bounds, relative to its position
    /// </summary>
    public Vector3 CurrentMax { get; protected set; }

    public Quaternion? CurrentRotation { get; protected set; }
    public Vector3? CurrentScale { get; protected set; }

    public SliceView<OCLayoutComponentBase> Children {
      get {
        //If we haven't been anbled, children count should _always_ be zero
        Assert.IsTrue(HasBeenEnabled || ChildrenCount == 0);
        return new SliceView<OCLayoutComponentBase>(ChildrenArray, ChildrenCount);
      }
    }

    public bool IsRoot {
      get {
        return Parent == null;
      }
    }

    public OCLayoutComponentBase Parent {
      get {
        if (transform.parent == null) {
          return null;
        }

        var layoutParent = NoAlloc<OCLayoutComponentBase>.GetComponent(transform.parent.gameObject);

        if (layoutParent != null && layoutParent.HasBeenEnabled) {
          return layoutParent;
        } else {
          return null;
        }
      }
    }

    public OCUnitsContext.Native UnitsContext {
      get {
        if (_cachedContext.IsDirty) {
          _cachedContext.UpdateIfDirty(gameObject);
        }
        return _cachedContext;
      }
    }

    /// <summary>
    /// Adds a request to propagate layout updates to descendants. Requests persist until they are
    /// unregistered, even if the component is disabled. If there are any requests, it will cause
    /// any layout update to this component to always propagate to all descendants.
    /// </summary>
    public void RegisterRequestForPropagatingLayoutUpdatesToDescendants(object request) {
      if (_requestsForPropogatingLayoutUpdatesToDescendants == null) {
        _requestsForPropogatingLayoutUpdatesToDescendants = new List<object>();
      }
      _requestsForPropogatingLayoutUpdatesToDescendants.Remove(request);
      _requestsForPropogatingLayoutUpdatesToDescendants.Add(request);
    }

    /// <summary>
    /// Removes a previously registered request.
    /// </summary>
    public void UnregisterRequestForPropogatingLayoutUpdatesToDescendants(object request) {
      if (_requestsForPropogatingLayoutUpdatesToDescendants == null) {
        return;
      }
      _requestsForPropogatingLayoutUpdatesToDescendants.Remove(request);
    }

    /// <summary>
    /// Returns whether or not there are any registered requests to propagate layout updates
    /// to all descendants.
    /// </summary>
    public bool ShouldPropagateLayoutUpdatesToDescendants => 
      _requestsForPropogatingLayoutUpdatesToDescendants != null && _requestsForPropogatingLayoutUpdatesToDescendants.Count > 0;

    public RectTransform GetRectTransform() {
      return NoAlloc<RectTransform>.GetComponent(gameObject);
    }

    public abstract void SetDirty();

    public virtual void OnUnitsContextDirtied() {
      _cachedContext.Dirty();
    }

    public OCLayoutAttachData GetAttachData() {
      return GetComponent<OCLayoutAttachData>();
    }

    public T GetAttachData<T>() where T : OCLayoutAttachData {
      return GetComponent<T>();
    }

    public virtual void OnCreateDefaultAttachData(OCLayoutAttachData data) { }

    public abstract LayoutRoutineDelegate GetLayoutRoutine();

    #endregion

    #region PROTECTED API

    protected virtual void OnApplyTransform() {
      if (!IsRoot) {
        transform.localPosition = CurrentPosition;

        if (CurrentRotation.HasValue) {
          transform.localRotation = CurrentRotation.Value;
        }

        if (CurrentScale.HasValue) {
          transform.localScale = CurrentScale.Value;
        }
      }

      var rt = GetRectTransform();
      if (rt != null) {
        if (!IsRoot) {
          rt.anchorMin = new Vector2(0.5f, 0.5f);
          rt.anchorMax = new Vector2(0.5f, 0.5f);

          float pivotX;
          if (Mathf.Abs(CurrentMax.x - CurrentMin.x) < Mathf.Epsilon) {
            pivotX = 0.5f;
          } else {
            pivotX = -CurrentMin.x / (CurrentMax.x - CurrentMin.x);
          }

          float pivotY;
          if (Mathf.Abs(CurrentMax.y - CurrentMin.y) < Mathf.Epsilon) {
            pivotY = 0.5f;
          } else {
            pivotY = -CurrentMin.y / (CurrentMax.y - CurrentMin.y);
          }


          rt.pivot = new Vector2(pivotX, pivotY);
        }

        rt.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, CurrentSize.x);
        rt.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, CurrentSize.y);

      }
    }

    protected internal virtual void OnLayoutUpdate() {
      unsafe {
        CurrentPosition = DataPtr->Transform->LocalPosition;
        CurrentMin = DataPtr->Transform->MinCorner - CurrentPosition;
        CurrentMax = DataPtr->Transform->MaxCorner - CurrentPosition;

        if (DataPtr->Transform->HasRotation) {
          CurrentRotation = DataPtr->Transform->LocalRotation;
        } else {
          CurrentRotation = null;
        }

        if (DataPtr->Transform->HasScale) {
          CurrentScale = DataPtr->Transform->LocalScale;
        } else {
          CurrentScale = null;
        }
      }

      OnApplyTransform();

#if ITK_19_PRESENT && LAYOUT_DRIVE_CLIP_MODEL
      var clipModel = GetComponent<ITK.ClipModel>();
      if (clipModel != null) {
        var bounds = new Bounds();
        bounds.SetMinMax(CurrentMin, CurrentMax);
        clipModel.SetLocalBounds(bounds, bounds);
      }
#endif

      GetComponents(_tmpLayoutListeners);
      foreach (var listener in _tmpLayoutListeners) {
        listener.OnApplyLayout(this);
      }
    }

    #endregion

    #region UNITY MESSAGES

    protected virtual void OnValidate() {
      SetDirty();
    }

    protected virtual void Awake() {
      CreateLayoutData();

#if UNITY_EDITOR
      GetComponents(_tmpAttachData);
      for (int i = 1; i < _tmpAttachData.Count; i++) {
        var toDelete = _tmpAttachData[i];
        EditorApplication.delayCall += () => {
          DestroyImmediate(toDelete);
        };
      }
      _tmpAttachData.Clear();
#endif
    }

    protected virtual void OnEnable() {
      HasBeenEnabled = true;

#if UNITY_EDITOR
      //Sometimes weird issues can happen where there are two layout components on the same object.
      //This should not be allowed and so we specifically check for it here
      GetComponents(_tmpLayoutComponents);
      if (_tmpLayoutComponents.Count != 1) {
        Debug.LogError($"The object {this.name} had more than one layout component!  This is not allowed, extra components have been deleted.", this);
        foreach (var other in _tmpLayoutComponents) {
          if (other != this) {
            DestroyImmediate(other);
          }
        }
      }

      //When executing in edit mode, after a domain reload Awake is not
      //called again.  We put this logic here to ensure we remain correctly
      //initialized in the editor after a domain reload

      unsafe {
        if (DataPtr == null) {
          CreateLayoutData();
        }
      }
#endif

      //We don't recieve dirty callbacks when disabled, make sure to invalidate our
      //units context cache, and our attach data if there is any
      _cachedContext.Dirty();
      GetAttachData()?.DirtyUnitsContext();

      RebuildChildrenArray();

      OnTransformParentChanged();
      OnTransformChildrenChanged();

      //Since we have been enabled, we notify any potential parent that their children have changed
      Parent?.OnTransformChildrenChanged();

      for (int i = 0; i < ChildrenCount; i++) {
        ChildrenArray[i].OnTransformParentChanged();
      }

      SetDirty();
    }

    protected virtual void OnDisable() {
      HasBeenEnabled = false;

#if UNITY_EDITOR
      unsafe {
        if (DataPtr != null) {
          DestroyLayoutData();
        }

        for (int i = 0; i < ChildrenCount; i++) {
          unsafe {
            if (ChildrenArray[i].DataPtr != null) {
              ChildrenArray[i].DataPtr->Parent = null;
              ChildrenArray[i].DataPtr->IndexInParent = 0;
            }
          }
        }
      }
#endif

      if (transform.parent?.GetComponent<OCLayoutComponentBase>() is OCLayoutComponentBase parent && parent != null) {
        parent.OnTransformChildrenChanged();
      }

      OCLayoutSingletonDriver.OnLayoutUpdate -= _applyLayoutDelegate;

      for (int i = 0; i < ChildrenCount; i++) {
        if (ChildrenArray[i] != null) {
          ChildrenArray[i].OnTransformParentChanged();
        }
      }

      ChildrenCount = 0;
    }

    protected virtual void OnDestroy() {
      unsafe {
        if (DataPtr != null) {
          DestroyLayoutData();
        }
      }
    }

    protected virtual void OnTransformParentChanged() {
      OnUnitsContextDirtied();

      if (!HasBeenEnabled) {
        return;
      }

      if (_applyLayoutDelegate == null) {
        _applyLayoutDelegate = ApplyLayout;
      }

      OCLayoutSingletonDriver.OnLayoutUpdate -= _applyLayoutDelegate;
      if (IsRoot) {
        OCLayoutSingletonDriver.OnLayoutUpdate += _applyLayoutDelegate;
      }

      SetDirty();
    }

    protected virtual void OnTransformChildrenChanged() {
      if (!HasBeenEnabled) {
        return;
      }

      RebuildChildrenArray();
      for (int i = 0; i < ChildrenCount; i++) {
        unsafe {
          if (ChildrenArray[i].DataPtr != null) {
            ChildrenArray[i].DataPtr->NeedsRebuild = true;
          }
        }
      }

      SetDirty();
    }

    protected virtual void OnDidApplyAnimationProperties() {
      if (!HasBeenEnabled) {
        return;
      }

      SetDirty();
    }

    protected static K GetComponentNoAlloc<K>(GameObject target) where K : Component {
      return NoAlloc<K>.GetComponent(target);
    }

    protected static K GetComponentNoAlloc<K>(Component target) where K : Component {
      return NoAlloc<K>.GetComponent(target.gameObject);
    }

    #endregion

    #region IMPLEMENTATION

    [NonSerialized]
    public DebugDataContainer DebugData;

    internal unsafe LayoutData* DataPtr;

    internal bool HasBeenEnabled = false;

    internal OCLayoutComponentBase[] ChildrenArray = new OCLayoutComponentBase[8];
    internal int ChildrenCount = 0;

    private static List<OCLayoutComponentBase> _tmpLayoutComponents = new List<OCLayoutComponentBase>();
    private static List<OCLayoutAttachData> _tmpAttachData = new List<OCLayoutAttachData>();
    private static List<IOCLayoutListener> _tmpLayoutListeners = new List<IOCLayoutListener>();

    private OCUnitsContext.Native _cachedContext;
    private Action _applyLayoutDelegate;

    [NonSerialized]
    internal List<object> _requestsForPropogatingLayoutUpdatesToDescendants = null;

    internal abstract void CreateLayoutData();
    internal abstract void DestroyLayoutData();

    internal abstract LayoutRoutineDelegate GetNonBurstLayoutRoutine();

    internal abstract void UpdateAttachData(OCLayoutAttachData data);

    internal void MarkAllAncestorsNeedRebuild() {
      unsafe {
#if UNITY_EDITOR
        int maxIter = 1000;
#endif

        var ptr = DataPtr;
        while (ptr != null) {
          if (ptr->NeedsRebuild) {
            return;
          }

          ptr->NeedsRebuild = true;
          ptr = ptr->Parent;

#if UNITY_EDITOR
          if (maxIter-- < 0) {
            throw new Exception("Found layout hierarchy cycle!");
          }
#endif
        }
      }
    }

    internal void ApplyLayout() {
      Profiler.BeginSample("Apply Layout", this);
      try {
        unsafe {
          if (DataPtr == null) {
            return;
          }

#if UNITY_EDITOR
          //When we are in edit-mode we always apply layout, because
          //we want to enforce that transforms are always stuck in place.
          //
          //At runtime we get more lenient.
          if (Application.isPlaying)
#endif
                    {
            if (!DataPtr->NeedsRebuild) {
              return;
            }
          }
        }

        LayoutEngine.ApplyLayout(this);
      } finally {
        Profiler.EndSample();
      }
    }

    internal void UpdateDebugData() {
      unsafe {
        DebugData.MinimumSize = *DataPtr->MinSize;
        DebugData.MaxumumSize = *DataPtr->MaxSize;
        DebugData.ProposedSize = *DataPtr->ProposedSize;
        DebugData.FinalSize = *DataPtr->FinalSize;

        DebugData.AttachMinimumSize = *DataPtr->AttachMinSize;
        DebugData.AttachMaximumSize = *DataPtr->AttachMaxSize;
        DebugData.AttachProposedSize = *DataPtr->AttachProposedSize;
        DebugData.AttachFinalSize = *DataPtr->AttachFinalSize;
        DebugData.AttachMinCorner = DataPtr->AttachTransform->MinCorner;
        DebugData.AttachMaxCorner = DataPtr->AttachTransform->MaxCorner;

        DebugData.LastUpdateTime = Time.realtimeSinceStartup;
        DebugData.LastUpdateFrameCount = Time.frameCount;
      }
    }

    private protected virtual void RebuildChildrenArray() {
      ChildrenCount = 0;
      if (!HasBeenEnabled) {
        return;
      }

      for (int i = 0; i < transform.childCount; i++) {
        var t = transform.GetChild(i);
        var child = t.GetComponent<OCLayoutComponentBase>();

        if (child == null || !child.isActiveAndEnabled) {
          continue;
        }

        if (ChildrenCount >= ChildrenArray.Length) {
          var newArray = new OCLayoutComponentBase[ChildrenCount * 2];
          Array.Copy(ChildrenArray, newArray, ChildrenArray.Length);
          ChildrenArray = newArray;
        }

        ChildrenArray[ChildrenCount++] = child;
      }
    }

    private static class NoAlloc<K> where K : Component {
      private static List<K> _tmpK = new List<K>();

      public static K GetComponent(GameObject target) {
#if UNITY_EDITOR
        if (Application.isEditor) {
          target.GetComponents(_tmpK);
          if (_tmpK.Count != 0) {
            return _tmpK[0];
          } else {
            return null;
          }
        } else
#endif
                {
          return target.GetComponent<K>();
        }
      }
    }

    public struct DebugDataContainer {
      public Vector3 MinimumSize;
      public Vector3 MaxumumSize;
      public Vector3 ProposedSize;
      public Vector3 FinalSize;

      public Vector3 AttachMinimumSize;
      public Vector3 AttachMaximumSize;
      public Vector3 AttachProposedSize;
      public Vector3 AttachFinalSize;
      public Vector3 AttachMinCorner;
      public Vector3 AttachMaxCorner;

      public float LastUpdateTime;
      public int LastUpdateFrameCount;
    }

    #endregion
  }
}

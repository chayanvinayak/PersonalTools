// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {
  using Units;

  [ExecuteAlways]
  [DisallowMultipleComponent]
  public abstract class OCLayoutAttachData : MonoBehaviour, IOCUnitsContextCache {

    #region PUBLIC API

    /// <summary>
    /// Marks the attach data as having changed, notifying to the layout system
    /// that any layout using the attach data will need to be recalculated.
    /// 
    /// IMPORTANT: You must always call SetDirty AFTER making the change to the
    /// attach data, not before.
    /// </summary>
    public void SetDirty() {
      var target = Target;

      if (target == null || !target.HasBeenEnabled) {
        return;
      }

      if (!(target.Parent is OCLayoutComponentBase parent)) {
        return;
      }

      target.SetDirty();
      parent.UpdateAttachData(this);

#if UNITY_EDITOR
      if (!Application.isPlaying) {
        UnityEditor.EditorUtility.SetDirty(this);
      }
#endif
    }

    public OCLayoutComponentBase Target {
      get {
        return GetComponent<OCLayoutComponentBase>();
      }
    }

    public OCUnitsContext.Native UnitsContext {
      get {
        _cachedContext.UpdateIfDirty(gameObject);
        return _cachedContext;
      }
    }

    public void OnUnitsContextDirtied() {
      _cachedContext.Dirty();
      SetDirty();
    }

    /// <summary>
    /// Copies the settings of this attach data to another attach data.  This will not
    /// copy things like event subscriptions, only the setting data that controls how
    /// the attach data affects the layout.
    /// </summary>
    public virtual void CopyTo(OCLayoutAttachData other) {
      other.SetDirty();
    }

    #endregion

    #region IMPLEMENTATION

    private OCUnitsContext.Native _cachedContext;
    private static readonly HideFlags _flags = HideFlags.HideInHierarchy | HideFlags.HideInInspector;

    internal void DirtyUnitsContext() {
      _cachedContext.Dirty();
    }

    protected virtual void Awake() {
      hideFlags = _flags;
    }

    protected virtual void OnValidate() {
      hideFlags = _flags;
      SetDirty();
    }

    protected virtual void OnTransformParentChanged() {
      OnUnitsContextDirtied();
    }

    protected virtual void OnDidApplyAnimationProperties() {
      SetDirty();
    }

    #endregion
  }
}

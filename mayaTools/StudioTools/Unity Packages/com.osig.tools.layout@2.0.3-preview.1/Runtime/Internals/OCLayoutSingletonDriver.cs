// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Profiling;

namespace OSIG.Tools.Layout.Internals {

  [ExecuteAlways]
  [AddComponentMenu("")]
  public class OCLayoutSingletonDriver : MonoBehaviour {

    public static bool IsPerformingLayoutUpdate { get; private set; }

    private static event Action _onPreLayoutUpdate;
    public static event Action OnPreLayoutUpdate {
      add {
        _onPreLayoutUpdate += value;
        EnsureInstanceExists();
      }
      remove {
        _onPreLayoutUpdate -= value;
      }
    }

    private static event Action _onLayoutUpdate;
    public static event Action OnLayoutUpdate {
      add {
        _onLayoutUpdate += value;
        EnsureInstanceExists();
      }
      remove {
        _onLayoutUpdate -= value;
      }
    }

    private static List<OCLayoutComponentBase> _toDirtyPostLayout = new List<OCLayoutComponentBase>();
    public static void QueueComponentForPostLayoutDirtying(OCLayoutComponentBase component) {
      _toDirtyPostLayout.Add(component);
    }

    /// <summary>
    /// Usually layout updates are performed at the end of a frame, inside of the LateUpdate callback.
    /// You can call this method to force a layout update to happen right away instead.  This method
    /// updates every layout component in the scene.
    /// </summary>
    public static void ForceUpdateNowForAllLayoutInScene() {
      try {
        _onPreLayoutUpdate?.Invoke();
      } catch (Exception e) {
        Debug.LogException(e);
      }

      try {
        IsPerformingLayoutUpdate = true;
        _onLayoutUpdate?.Invoke();
      } finally {
        IsPerformingLayoutUpdate = false;
      }

      if (_toDirtyPostLayout.Count > 0) {
        Profiler.BeginSample("Post Layout Dirtying");
        for (int i = 0; i < _toDirtyPostLayout.Count; i++) {
          _toDirtyPostLayout[i].SetDirty();
        }
        _toDirtyPostLayout.Clear();
        Profiler.EndSample();
      }
    }

    private static OCLayoutSingletonDriver _instance;

    private static void EnsureInstanceExists() {
      if (_instance != null) {
        return;
      }

      var resources = Resources.FindObjectsOfTypeAll<OCLayoutSingletonDriver>();
      foreach (var driver in resources) {
        if (driver.gameObject.scene != null) {
          _instance = driver;
          break;
        }
      }

      if (_instance != null) {
        _instance.gameObject.SetActive(true);
        _instance.enabled = true;
        return;
      }

      GameObject obj = new GameObject("__Layout Driver");
      _instance = obj.AddComponent<OCLayoutSingletonDriver>();
    }

    private void Awake() {
#if UNITY_EDITOR
      if (OCLayoutPreferences.HideSingletonInHierarchy) {
        gameObject.hideFlags = HideFlags.HideAndDontSave;
      } else {
        gameObject.hideFlags = HideFlags.DontSave;
      }
#endif

      if (Application.isPlaying) {
        DontDestroyOnLoad(gameObject);
      }

      if (_instance == null) {
        _instance = this;
      }

      if (_instance != this) {
        DestroyImmediate(gameObject);
      }
    }

    private void LateUpdate() {
#if UNITY_EDITOR
      Profiler.BeginSample("Check Hide Flags (editor only)");
      if (OCLayoutPreferences.HideSingletonInHierarchy) {
        gameObject.hideFlags = HideFlags.HideAndDontSave;
      } else {
        gameObject.hideFlags = HideFlags.DontSave;
      }
      Profiler.EndSample();
#endif

      ForceUpdateNowForAllLayoutInScene();
    }
  }
}

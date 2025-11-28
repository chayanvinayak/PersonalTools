// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System;
using System.Reflection;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityObject = UnityEngine.Object;

/// <summary>
/// The EditorHeaderIcons class allows you to add your own UI elements into the headers of
/// components and scriptable objects.  Call an Add method inside a static constructor, or
/// inside any method that gets initialized after a domain reload, like a method tagged
/// with InitializeOnLoad.
///
/// The delegate you add will get called inside an OnGUI cycle.  You should use the non-layout
/// variants of GUI methods to draw items or create interactions.  You are passed in the rect
/// that is available to you, as well as the target objects being edited.  You can optionally
/// return a bool that determines whether or not your method actually drew anything.  You can
/// use this to optionally hide your icon based on some sort of calculated condition.
///
/// This class also provides some helper overloads, AddForType and AddForEditor.
/// AddForType adds a drawer that will only be active for targets of the given type.
/// AddForEditor adds a drawer that will only be active for targets using a given custom editor.
/// </summary>
public static class EditorHeaderIcons {

  #region PUBLIC API

  public static GUIStyle ButtonStyle {
    get {
      if (_cachedButtonStyle == null) {
        _cachedButtonStyle = GUI.skin.FindStyle("IconButton");
      }
      return _cachedButtonStyle;
    }
  }

  public static void Add(Func<Rect, UnityObject[], bool> drawer) {
    _drawersToAdd.Add(drawer);

    if (!_isTryingToAdd) {
      _isTryingToAdd = true;
      EditorApplication.update += TryToAdd;
    }
  }

  public static void Add(Action<Rect, UnityObject[]> drawer) {
    Add((rect, targets) => {
      drawer(rect, targets);
      return true;
    });
  }

  public static void AddForType<T>(Func<Rect, UnityObject[], bool> drawer) where T : UnityObject {
    Add((rect, targets) => {
      if (targets[0] is T) {
        return drawer(rect, targets);
      } else {
        return false;
      }
    });
  }

  public static void AddForType<T>(Action<Rect, UnityObject[]> drawer) where T : UnityObject {
    AddForType<T>((rect, targets) => {
      drawer(rect, targets);
      return true;
    });
  }

  public static void AddForType<T>(Func<Rect, T[], bool> drawer) where T : UnityObject {
    T[] tArray = null;
    AddForType<T>((rect, targets) => {
      if (tArray == null || tArray.Length != targets.Length) {
        tArray = new T[targets.Length];
      }

      for (int i = 0; i < targets.Length; i++) {
        tArray[i] = targets[i] as T;
      }

      return drawer(rect, tArray);
    });
  }

  public static void AddForType<T>(Action<Rect, T[]> drawer) where T : UnityObject {
    AddForType<T>((rect, targets) => {
      drawer(rect, targets);
      return true;
    });
  }

  public static void AddForEditor<T>(Func<Rect, UnityObject[], bool> drawer) where T : Editor {
    Add((rect, targets) => {
      var editorType = GetDefaultEditorTypeForTarget(targets[0]);
      if (editorType == typeof(T) || editorType.IsSubclassOf(typeof(T))) {
        return drawer(rect, targets);
      } else {
        return false;
      }
    });
  }

  public static void AddForEditor<T>(Action<Rect, UnityObject[]> drawer) where T : Editor {
    AddForEditor<T>((rect, targets) => {
      drawer(rect, targets);
      return true;
    });
  }

  public static Type GetDefaultEditorTypeForTarget(UnityObject target) {
    if (!_targetToEditorCache.TryGetValue(target.GetType(), out Type editorType)) {
      var editor = Editor.CreateEditor(target);
      if (editor == null) {
        throw new InvalidOperationException("Could not create editor for target " + target);
      }

      editorType = editor.GetType();
      _targetToEditorCache[target.GetType()] = editorType;

      UnityObject.DestroyImmediate(editor);
    }

    return editorType;
  }

  #endregion

  #region IMPLEMENTATION

  private const string IS_BROKEN_KEY = "Protokit_ScriptingUtilities_EditorHeaderIcons_IsBroken";

  private static Dictionary<Type, Type> _targetToEditorCache = new Dictionary<Type, Type>();
  private static List<Func<Rect, UnityObject[], bool>> _drawersToAdd = new List<Func<Rect, UnityObject[], bool>>();
  private static bool _isTryingToAdd = false;

  private static GUIStyle _cachedButtonStyle;

  private static bool IsBroken {
    get => SessionState.GetBool(IS_BROKEN_KEY, defaultValue: false);
    set => SessionState.SetBool(IS_BROKEN_KEY, value);
  }

  private static void TryToAdd() {
    try {
      if (IsBroken) {
        return;
      }

      var listField = typeof(EditorGUIUtility).GetField("s_EditorHeaderItemsMethods", BindingFlags.NonPublic | BindingFlags.Static);
      if (listField == null) {
        throw new InvalidOperationException("Internal api has changed, could not find s_EditorHeaderItemsMethods.");
      }

      var listObj = listField.GetValue(null);

      //If the list is null, it hasn't been populated yet, so we need to wait for Unity to do its own initialization
      //before we can add our own
      if (listObj == null) {
        return;
      }

      if (!(listObj is IList list)) {
        throw new InvalidOperationException("Internal api has changed, s_EditorHeaderItemsMethods is no longer an IList.");
      }

      var delegateType = typeof(EditorGUIUtility).GetNestedType("HeaderItemDelegate", BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static);
      if (delegateType == null) {
        throw new InvalidOperationException("Internal api has changed, Could not find HeaderItemDelegate.");
      }

      foreach (var toAdd in _drawersToAdd) {
        var newDelegate = Delegate.CreateDelegate(delegateType, toAdd.Target, toAdd.Method);
        list.Add(newDelegate);
      }

      _drawersToAdd.Clear();
      _isTryingToAdd = false;

    } catch (Exception e) {
      IsBroken = true;
      Debug.LogException(e);
      Debug.LogError("An error was encountered while trying to set custom editor titlebar drawers.");
    } finally {
      if (IsBroken) {
        _drawersToAdd.Clear();
        _isTryingToAdd = false;
      }

      if (!_isTryingToAdd) {
        EditorApplication.update -= TryToAdd;
      }
    }
  }
  #endregion
}
#endif

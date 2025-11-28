// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System;
using System.Linq;
using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout.Internals {

  [InitializeOnLoad]
  public static class OCLayoutHierarchyViewer {

    private static Dictionary<Type, (GUIContent, float)> _typeCache = new Dictionary<Type, (GUIContent, float)>();
    private static List<OCLayoutComponentBase> _tmpComponents = new List<OCLayoutComponentBase>();

    static OCLayoutHierarchyViewer() {
      EditorApplication.hierarchyWindowItemOnGUI += drawName;
    }

    private static void drawName(int instanceID, Rect selectionRect) {
      if (!OCLayoutPreferences.ShowTypeNamesInHierarchy) {
        return;
      }

      GameObject gameObject = EditorUtility.InstanceIDToObject(instanceID) as GameObject;
      if (gameObject == null) {
        return;
      }

      gameObject.GetComponents(_tmpComponents);
      if (_tmpComponents.Count == 0) {
        return;
      }

      var component = _tmpComponents[0];

      (GUIContent content, float width) value;
      if (!_typeCache.TryGetValue(component.GetType(), out value)) {
        var attr = component.GetType().GetCustomAttribute<AddComponentMenu>();

        string name;
        if (attr != null) {
          name = attr.componentMenu.Split(new char[] { '/' }, StringSplitOptions.RemoveEmptyEntries).Last();
        } else {
          name = component.GetType().Name;
        }

        if (name.StartsWith("OC Layout ")) {
          name = name.Replace("OC Layout ", "");
        }

        value.content = new GUIContent($"[{name}]");
        value.width = EditorStyles.label.CalcSize(value.content).x;
        _typeCache[component.GetType()] = value;
      }

      selectionRect.x = selectionRect.xMax - value.width - OCLayoutPreferences.HierarchyTypeNameOffset;
      selectionRect.width = value.width;

      var prevColor = GUI.color;
      GUI.color = OCLayoutPreferences.HierarchyTypeNameColor;
      EditorGUI.LabelField(selectionRect, value.content, EditorStyles.label);
      GUI.color = prevColor;
    }
  }
}
#endif

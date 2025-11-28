// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomEditor(typeof(PrefabVariantAnimator))]
  public class PrefabVariantAnimatorEditor : StateMachineDefinitionComponentEditor {

    private bool _showingPaths = false;
    private bool _showingUnbound = false;
    private string _selectedPath = "";

    [NonSerialized]
    private List<EditorCurveBinding> _bindings = null;
    [NonSerialized]
    private List<PropertyModification> _unboundMods = null;
    [NonSerialized]
    private List<GUIContent> _unboundContent = new List<GUIContent>();

    public new PrefabVariantAnimator target => (PrefabVariantAnimator)base.target;

    protected override void OnEnable() {
      base.OnEnable();

      Hide("_generatedDependencyHash");

      Draw("_excludedProperties", DrawExcludedProperties);
    }

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      if (serializedObject.FindProperty("_basePrefab").objectReferenceValue == null) {
        EditorGUILayout.HelpBox("The Base Prefab must be assigned for Prefab Variant Animator to function.  " +
                                "Assign the root prefab that all of your prefab variants inherit from.", MessageType.Warning);
      }
    }

    private void DrawExcludedProperties(SerializedProperty excludedProperties) {
      _showingPaths = EditorGUILayout.Foldout(_showingPaths, "Property Info", toggleOnLabelClick: true);
      if (!_showingPaths) {
        return;
      }

      using (new EditorGUI.IndentLevelScope()) {
        if (_bindings == null || _unboundMods == null) {
          target.CalculateAllBindings(out _bindings, out _unboundMods);

          _unboundContent.Clear();
          foreach (var mod in _unboundMods) {
            bool isIgnorableMod = false;

            if (mod.target is Transform transform) {
              switch (mod.propertyPath) {
                case "m_RootOrder":
                case "m_LocalEulerAnglesHint.x":
                case "m_LocalEulerAnglesHint.y":
                case "m_LocalEulerAnglesHint.z":
                  isIgnorableMod = true;
                  break;
              }
            } else if (mod.propertyPath == "m_Name") {
              isIgnorableMod = true;
            }

            if (isIgnorableMod) {
              continue;
            }

            _unboundContent.Add(new GUIContent($"{mod.target.GetType().FullName}.{mod.propertyPath} = {mod.value}"));
          }
        }

        if (_unboundContent.Count != 0) {
          EditorGUILayout.HelpBox("There are some prefab changes that could not be animated.  Check out below for more information.\n\n" +
                                  "Note that strings, or properties inside of lists cannot be animated.", MessageType.Warning);
          _showingUnbound = EditorGUILayout.Foldout(_showingUnbound, "Un-animatable Properties", toggleOnLabelClick: true);
          if (_showingUnbound) {
            using (new EditorGUI.IndentLevelScope()) {
              foreach (var content in _unboundContent) {
                EditorGUILayout.LabelField(content);
              }
            }
          }

          GUILayout.Space(20);
        }

        foreach (var partialPath in _bindings.Select(b => b.path).Distinct().OrderBy(p => p)) {
          string path;
          if (partialPath == "") {
            path = "Root";
          } else {
            path = "Root/" + partialPath;
          }

          using (var check = new EditorGUI.ChangeCheckScope()) {
            bool isSelected = EditorGUILayout.ToggleLeft(path, _selectedPath == partialPath);

            if (check.changed && isSelected) {
              _selectedPath = partialPath;
            }
          }
        }

        GUILayout.Space(EditorGUIUtility.singleLineHeight);

        Type prevType = null;
        foreach (var binding in _bindings.Where(b => b.path == _selectedPath).
                                          OrderBy(b => b.type.FullName).
                                          ThenBy(b => b.propertyName)) {

          if (binding.type != prevType) {
            EditorGUILayout.LabelField(binding.type.FullName);
          }
          prevType = binding.type;

          using (new EditorGUI.IndentLevelScope()) {
            EditorGUILayout.LabelField(binding.propertyName);
          }
        }
      }
    }
  }
}

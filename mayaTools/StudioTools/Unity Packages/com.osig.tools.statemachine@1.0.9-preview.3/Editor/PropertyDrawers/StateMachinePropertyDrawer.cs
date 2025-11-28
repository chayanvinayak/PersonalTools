// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(StateMachine))]
  public class StateMachinePropertyDrawer : PropertyDrawer {

    private static StateMachine.PropertyNamesContainer Props = StateMachine.PropertyNames;

    public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
      Draw(position, property, label, draw: true);
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return Draw(default, property, label, draw: false);
    }

    private IEnumerable<SerializedProperty> GetProps(SerializedProperty property) {
      yield return property.FindPropertyRelative(Props.DEFINITION);
      yield return property.FindPropertyRelative(Props.UPDATE_EVERTY_FRAME);
      yield return property.FindPropertyRelative(Props.EVENTS);
      yield return property.FindPropertyRelative(Props.VARIABLE_BINDINGS);
    }

    private float GetSubPropHeight(SerializedProperty property, SerializedProperty prop) {
      if (prop.name == Props.VARIABLE_BINDINGS) {
        return CalcBindingsHeight(property, prop);
      } else {
        return EditorGUI.GetPropertyHeight(prop, includeChildren: true);
      }
    }

    private float CalcBindingsHeight(SerializedProperty property, SerializedProperty bindingContainer) {
      return DrawBindings(new Rect(0, 0, 0, 0), property, bindingContainer, draw: false);
    }

    private float Draw(Rect position, SerializedProperty property, GUIContent label, bool draw = true) {
      //BUG: Unity re-uses the guicontent instance!  this causes the actual label value to be
      //     modified before we get to the part where we draw it.
      label = new GUIContent(label.text, label.tooltip);

      var prevLabel = EditorGUIUtility.labelWidth;
      var defProp = property.FindPropertyRelative(Props.DEFINITION);
      StateMachineDefinition def = defProp.objectReferenceValue as StateMachineDefinition; ;
      if (def != null) {
        StateRef.PushContext(def.StateRefContext);
      } else {
        StateRef.PushContext(null);
      }

      try {
        EnsureBindingsAreCorrect(property);
        foreach (var prop in GetProps(property)) {
          position.height = GetSubPropHeight(property, prop);

          if (prop.name == Props.DEFINITION) {
            DrawDefinition(position, property, prop, def, draw);

            position.x += 15;
            position.width -= 15;
            EditorGUIUtility.labelWidth -= 15;
          } else if (prop.name == Props.VARIABLE_BINDINGS) {
            DrawBindings(position, property, prop, draw);
          } else {
            if (draw) {
              EditorGUI.PropertyField(position, prop, includeChildren: true);
            }
          }

          position.y += position.height;

          if (!property.isExpanded) {
            break;
          }
        }
      } finally {
        EditorGUIUtility.labelWidth = prevLabel;
        StateRef.PopContext();
      }

      return position.y;
    }

    private void DrawDefinition(Rect position, SerializedProperty property, SerializedProperty prop, StateMachineDefinition def, bool draw) {
      Rect propertyRect = position;
      propertyRect.x += EditorGUIUtility.labelWidth;
      propertyRect.width -= EditorGUIUtility.labelWidth;

      Rect symbolRect = propertyRect;
      symbolRect.width = EditorGUIUtility.singleLineHeight;
      symbolRect.x = propertyRect.xMin - symbolRect.width;

      if (!prop.hasMultipleDifferentValues) {
        if (def == null) {
          if (draw) {
            var plusContent = new GUIContent(EditorGUIUtility.IconContent("Toolbar Plus"));
            plusContent.tooltip = "Create Compatible StateMachine Definition";
            if (GUI.Button(symbolRect, plusContent, GUIStyle.none)) {
              CreateNewDefinition(property, prop);
            }
          }
        } else {
          var attrs = fieldInfo.GetCustomAttributes<StateMachineRequirementAttribute>();
          string finalMessage = "This StateMachine has certain requirements that are not being met:\n";
          bool anyInvalid = false;
          foreach (var attr in attrs) {
            if (!attr.IsSatisfied(def, out string message)) {
              anyInvalid = true;
              finalMessage = finalMessage + "\n" + message;
            }
          }

          if (anyInvalid) {
            if (draw) {
              var warncontent = new GUIContent(EditorGUIUtility.IconContent("console.warnicon.sml"));
              warncontent.tooltip = finalMessage;

              GUI.Box(symbolRect, warncontent, GUIStyle.none);
            }
          }
        }
      }

      Rect foldoutPos = position;
      foldoutPos.width = EditorGUIUtility.labelWidth;
      if (draw) {
        EditorGUI.PropertyField(foldoutPos, property, includeChildren: false);
      }

      if (draw) {
        var prevIndent = EditorGUI.indentLevel;
        EditorGUI.indentLevel = 0;
        EditorGUI.PropertyField(propertyRect, prop, GUIContent.none, includeChildren: true);
        EditorGUI.indentLevel = prevIndent;
      }
    }

    private void CreateNewDefinition(SerializedProperty property, SerializedProperty prop) {
      string defaultName = property.serializedObject.targetObject.GetType().Name + " State Machine Definition";
      string path = EditorUtility.SaveFilePanelInProject("Save New State Machine Definition", "New State Machine Definition", "asset", "");

      if (string.IsNullOrEmpty(path)) {
        return;
      }

      var def = ScriptableObject.CreateInstance<StateMachineDefinition>();
      prop.objectReferenceValue = def;

      AssetDatabase.CreateAsset(def, path);

      foreach (var attr in fieldInfo.GetCustomAttributes<StateMachineRequirementAttribute>()) {
        attr.OnCreateSatisfactoryMachine(def);
      }

      AssetDatabase.SaveAssets();
    }

    private float DrawBindings(Rect rect, SerializedProperty property, SerializedProperty bindingContainer, bool draw = true) {
      //No multi-edit for bindings
      if (property.serializedObject.targetObjects.Length > 1) {
        return rect.yMin;
      }

      var defProp = property.FindPropertyRelative(Props.DEFINITION);
      if (!(defProp.objectReferenceValue is StateMachineDefinition def)) {
        return rect.yMin;
      }

      if (!def.Components.OfType<IWillCreateVariable>().Any()) {
        return rect.yMin;
      }

      rect.height = EditorGUIUtility.singleLineHeight;

      if (draw) {
        EditorGUI.PropertyField(rect, bindingContainer, includeChildren: false);
      }

      rect.y += rect.height;

      if (!bindingContainer.isExpanded) {
        return rect.yMin;
      }

      void DrawFor<T>(string propertyName) {
        var bindingsProperty = property.FindPropertyRelative(propertyName);
        var components = def.Components.OfType<IWillCreateVariable>().Where(v => v.VariableType == typeof(T)).ToList();

        foreach (var component in components) {
          SerializedProperty bindingProp = null;
          for (int i = 0; i < bindingsProperty.arraySize; i++) {
            var potentialProp = bindingsProperty.GetArrayElementAtIndex(i);
            var bindingRef = potentialProp.FindPropertyRelative(Props.BINDING_REF);
            if (bindingRef.objectReferenceValue == (StateMachineDefinitionComponent)component) {
              bindingProp = potentialProp;
              break;
            }
          }

          if (bindingProp == null) {
            Debug.LogWarning("Something went wrong");
            continue;
          }

          var eventProp = bindingProp.FindPropertyRelative("OnBindingChanged");

          rect.height = EditorGUI.GetPropertyHeight(eventProp, includeChildren: true);
          if (draw) {
            EditorGUI.PropertyField(rect, eventProp, includeChildren: true);
            EditorGUI.PropertyField(rect, eventProp, new GUIContent("On " + component.VariableName + " Changed"), includeChildren: true);
          }
          rect.y += rect.height;
        }
      }

      DrawFor<bool>(Props.BOOL_BINDINGS);
      DrawFor<int>(Props.INT_BINDINGS);
      DrawFor<float>(Props.FLOAT_BINDINGS);
      DrawFor<Color>(Props.COLOR_BINDINGS);
      DrawFor<Vector2>(Props.VEC2_BINDINGS);
      DrawFor<Vector3>(Props.VEC3_BINDINGS);
      DrawFor<Vector4>(Props.VEC4_BINDINGS);
      DrawFor<Quaternion>(Props.QUAT_BINDINGS);
      DrawFor<string>(Props.STRING_BINDINGS);
      DrawFor<Material>(Props.MAT_BINDINGS);
      DrawFor<Texture2D>(Props.TEX_BINDINGS);
      DrawFor<Sprite>(Props.SPRITE_BINDINGS);

      return rect.yMin;
    }

    private void EnsureBindingsAreCorrect(SerializedProperty property) {
      //No multi-edit for bindings
      if (property.serializedObject.targetObjects.Length > 1) {
        return;
      }

      var defProp = property.FindPropertyRelative(Props.DEFINITION);
      if (!(defProp.objectReferenceValue is StateMachineDefinition def)) {
        return;
      }

      void EnsureFor<T>(string propertyName) {
        var bindingsArray = property.FindPropertyRelative(propertyName);
        var bindingComponents = def.Components.Where(c => c is IWillCreateVariable v && v.VariableType == typeof(T)).ToList();
        var bindingsToAdd = bindingComponents.ToList();

        //Delete all bindings that don't reference a binding in the specified definition
        for (int i = 0; i < bindingsArray.arraySize; i++) {
          var binding = bindingsArray.GetArrayElementAtIndex(i);
          var bindingRef = binding.FindPropertyRelative("BindingRef");

          //Don't add a binding if it is already in the binding list
          bindingsToAdd.Remove(bindingRef.objectReferenceValue as StateMachineDefinitionComponent);

          if (!bindingComponents.Contains(bindingRef.objectReferenceValue as StateMachineDefinitionComponent)) {
            int prevArraySize = bindingsArray.arraySize;
            while (bindingsArray.arraySize == prevArraySize) {
              bindingsArray.DeleteArrayElementAtIndex(i);
            }
            i--;
          }
        }

        foreach (var bindingToAdd in bindingsToAdd) {
          bindingsArray.InsertArrayElementAtIndex(bindingsArray.arraySize);
          var newBinding = bindingsArray.GetArrayElementAtIndex(bindingsArray.arraySize - 1);
          var bindingRef = newBinding.FindPropertyRelative("BindingRef");
          bindingRef.objectReferenceValue = bindingToAdd;
        }
      }

      EnsureFor<bool>(Props.BOOL_BINDINGS);
      EnsureFor<int>(Props.INT_BINDINGS);
      EnsureFor<float>(Props.FLOAT_BINDINGS);
      EnsureFor<Color>(Props.COLOR_BINDINGS);
      EnsureFor<Vector2>(Props.VEC2_BINDINGS);
      EnsureFor<Vector3>(Props.VEC3_BINDINGS);
      EnsureFor<Vector4>(Props.VEC4_BINDINGS);
      EnsureFor<Quaternion>(Props.QUAT_BINDINGS);
      EnsureFor<string>(Props.STRING_BINDINGS);
      EnsureFor<Material>(Props.MAT_BINDINGS);
      EnsureFor<Texture2D>(Props.TEX_BINDINGS);
      EnsureFor<Sprite>(Props.SPRITE_BINDINGS);
    }
  }
}

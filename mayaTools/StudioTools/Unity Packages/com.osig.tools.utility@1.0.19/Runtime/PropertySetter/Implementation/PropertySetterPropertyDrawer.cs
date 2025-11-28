// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System;
using System.Linq;
using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEditor;

namespace OSIG.Tools.PropertySetter {

  [CustomPropertyDrawer(typeof(PropertySetterBase), useForChildren: true)]
  internal class PropertySetterPropertyDrawer : PropertyDrawer {

    private const string TARGET_P = nameof(PropertySetterBase.Target);
    private const string NAME_P = nameof(PropertySetterBase.Name);
    private const string SETTER_P = nameof(PropertySetterBase.Setter);

    private Dictionary<string, DrawerData> _propertyToData = new Dictionary<string, DrawerData>();

    private class DrawerData {
      public List<PerInstanceProperties> PerInstance = new List<PerInstanceProperties>();

      public List<Type> AvailableTypes;
      public List<EntryInfo> AvailableProperties;
      public List<EntryInfo> AvailableMethods;
    }

    private struct EntryInfo {
      public Type TargetType;
      public string TargetName;
    }

    private struct PerInstanceProperties {
      public SerializedObject Obj;
      public SerializedProperty TargetProp;
      public SerializedProperty NameProp;
      public SerializedProperty SetterProp;

      public bool IsValid(List<EntryInfo> availableProperties, List<EntryInfo> availableMethods) {
        Type selectedType = TargetProp.objectReferenceValue?.GetType();
        if (selectedType == null) {
          return false;
        }

        foreach (var prop in availableProperties) {
          if (prop.TargetType == selectedType && prop.TargetName == NameProp.stringValue) {
            return true;
          }
        }

        foreach (var method in availableMethods) {
          if (method.TargetType == selectedType && method.TargetName == NameProp.stringValue) {
            return true;
          }
        }

        return false;
      }
    }

    public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
      if (!_propertyToData.TryGetValue(property.propertyPath, out DrawerData data)) {
        data = new DrawerData();
        _propertyToData[property.propertyPath] = data;
      }

      var targetObjects = property.serializedObject.targetObjects;
      if (!data.PerInstance.Select(s => s.Obj.targetObject).SequenceEqual(targetObjects)) {
        foreach (var instance in data.PerInstance) {
          instance.Obj.Dispose();
        }

        data.PerInstance.Clear();

        property.serializedObject.ApplyModifiedProperties();

        foreach (var target in targetObjects) {
          PerInstanceProperties instance = new PerInstanceProperties();
          instance.Obj = new SerializedObject(target);

          var instanceProp = instance.Obj.FindProperty(property.propertyPath);

          instance.TargetProp = instanceProp.FindPropertyRelative(TARGET_P);
          instance.NameProp = instanceProp.FindPropertyRelative(NAME_P);
          instance.SetterProp = instanceProp.FindPropertyRelative(SETTER_P);

          data.PerInstance.Add(instance);
        }
      }

      foreach (var instance in data.PerInstance) {
        instance.Obj.Update();
      }

      if (data.AvailableTypes == null || data.AvailableMethods == null || data.AvailableProperties == null) {
        RecalcAvailableEntries(data);
      }

      var targetProp = property.FindPropertyRelative(TARGET_P);
      var nameProp = property.FindPropertyRelative(NAME_P);
      var setterProp = property.FindPropertyRelative(SETTER_P);

      bool isDifferent = nameProp.hasMultipleDifferentValues ||
                         setterProp.hasMultipleDifferentValues ||
                         data.PerInstance.Select(i => i.TargetProp.objectReferenceValue?.GetType()).
                                          Distinct().
                                          Count() != 1;

      int numValid = data.PerInstance.Where(i => i.IsValid(data.AvailableProperties, data.AvailableMethods)).Count();
      bool isValid;
      if (numValid < targetObjects.Length) {
        isValid = false;
        if (numValid == 0) {
          //If there are none valid, then we always set isDifferent to false
          //Even if there are property differences, all invalid is a conceptually uniform state
          isDifferent = false;
        } else {
          //If there are some that are valid and some that are not, always override
          //isDifferent to true
          isDifferent = true;
        }
      } else {
        isValid = true;
      }

      EditorGUI.showMixedValue = isDifferent;

      GUIContent buttonContent;
      if (!isValid) {
        buttonContent = new GUIContent("None");
      } else {
        buttonContent = new GUIContent(data.PerInstance[0].TargetProp.objectReferenceValue.GetType().Name + "." + nameProp.stringValue);
      }

      EditorGUI.PrefixLabel(position, label);

      position.x += EditorGUIUtility.labelWidth;
      position.width -= EditorGUIUtility.labelWidth;

      bool shouldShow = EditorGUI.DropdownButton(position, buttonContent, FocusType.Keyboard);

      if (shouldShow) {
        ShowMenu(property, data);
      }

      EditorGUI.showMixedValue = false;
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return EditorGUIUtility.singleLineHeight;
    }

    private void ShowMenu(SerializedProperty property, DrawerData data) {
      var propertyType = GetPropertyType();
      var targetProp = property.FindPropertyRelative(TARGET_P);
      var nameProp = property.FindPropertyRelative(NAME_P);
      var setterProp = property.FindPropertyRelative(SETTER_P);

      GenericMenu menu = new GenericMenu();
      menu.AddItem(new GUIContent("None"), on: data.PerInstance.All(i => !i.IsValid(data.AvailableProperties, data.AvailableMethods)), () => {
        targetProp.objectReferenceValue = null;
        nameProp.stringValue = null;
        setterProp.intValue = 0;
        property.serializedObject.ApplyModifiedProperties();
      });

      if (data.AvailableTypes.Count != 0) {
        menu.AddSeparator("");

        foreach (var type in data.AvailableTypes) {
          var propertiesForType = data.AvailableProperties.Where(p => p.TargetType == type).ToList();
          var methodsForType = data.AvailableMethods.Where(m => m.TargetType == type).ToList();

          void AddEntries(List<EntryInfo> entries, PropertySetterBase.SetterType setterType) {
            foreach (var entry in entries) {
              bool on = data.PerInstance.All(p => p.TargetProp.objectReferenceValue?.GetType() == type) &&
                        nameProp.stringValue == entry.TargetName &&
                        setterProp.intValue == (int)setterType;

              menu.AddItem(new GUIContent($"{type.Name}/{entry.TargetName}"), on, () => {
                foreach (var instance in data.PerInstance) {
                  instance.TargetProp.objectReferenceValue = (instance.Obj.targetObject as Component).GetComponent(type);
                  instance.Obj.ApplyModifiedProperties();
                }

                property.serializedObject.Update();
                nameProp.stringValue = entry.TargetName;
                setterProp.intValue = (int)setterType;
                property.serializedObject.ApplyModifiedProperties();
              });
            }
          }

          if (propertiesForType.Count != 0) {
            menu.AddDisabledItem(new GUIContent($"{type.Name}/Properties"), on: false);

            AddEntries(propertiesForType, PropertySetterBase.SetterType.Property);
          }

          if (propertiesForType.Count != 0 && methodsForType.Count != 0) {
            menu.AddSeparator(type.Name + "/");
          }

          if (methodsForType.Count != 0) {
            menu.AddDisabledItem(new GUIContent($"{type.Name}/Methods"), on: false);

            AddEntries(methodsForType, PropertySetterBase.SetterType.Method);
          }
        }
      }

      menu.ShowAsContext();
    }

    private void RecalcAvailableEntries(DrawerData data) {
      var propertyType = GetPropertyType();

      data.AvailableProperties = new List<EntryInfo>();
      data.AvailableMethods = new List<EntryInfo>();

      data.AvailableTypes = new List<Type>();
      foreach (var component in (data.PerInstance[0].Obj.targetObject as Component).GetComponents<Component>()) {
        if (!data.AvailableTypes.Contains(component.GetType())) {
          data.AvailableTypes.Add(component.GetType());
        }
      }

      //Restrict based on presence on remaining targets
      for (int i = 1; i < data.PerInstance.Count; i++) {
        var types = (data.PerInstance[i].Obj.targetObject as Component).
                    GetComponents<Component>().
                    Select(c => c.GetType());

        data.AvailableTypes = data.AvailableTypes.Intersect(types).ToList();
      }

      foreach (var type in data.AvailableTypes) {
        foreach (var prop in type.GetProperties(BindingFlags.Public | BindingFlags.Instance)) {
          if (prop.PropertyType == propertyType && prop.CanWrite) {
            data.AvailableProperties.Add(new EntryInfo() {
              TargetType = type,
              TargetName = prop.Name
            });
          }
        }

        foreach (var method in type.GetMethods(BindingFlags.Public | BindingFlags.Instance)) {
          if (IsValidSetterMethod(method, propertyType)) {
            data.AvailableMethods.Add(new EntryInfo() {
              TargetType = type,
              TargetName = method.Name
            });
          }
        }
      }
    }

    private bool IsValidSetterMethod(MethodInfo method, Type propertyType) {
      //No special or compiler-generated methods allowed
      if (method.IsSpecialName) {
        return false;
      }

      //No generic methods allowed, wouldn't know how to resolve them
      if (method.IsGenericMethod) {
        return false;
      }

      //Return type must be void, we are looking for Pure Setter methods
      if (method.ReturnType != typeof(void)) {
        return false;
      }

      //Only accept methods with exactly one parameter of the expected type
      return method.GetParameters().
                    Select(p => p.ParameterType).
                    SequenceEqual(new Type[] { propertyType });
    }

    private Type GetPropertyType() {
      var type = fieldInfo.FieldType;

      if (type.IsArray) {
        type = type.GetElementType();
      }

      if (type.IsGenericType && type.GetGenericTypeDefinition() == typeof(List<>)) {
        type = type.GetGenericArguments()[0];
      }

      while (true) {
        if (type.IsGenericType && type.GetGenericTypeDefinition() == typeof(PropertySetter<>)) {
          Assert.AreEqual(1, type.GetGenericArguments().Length);
          return type.GetGenericArguments()[0];
        }

        if (type.BaseType == null || type.BaseType == type) {
          throw new Exception();
        }

        type = type.BaseType;
      }
    }
  }
}
#endif

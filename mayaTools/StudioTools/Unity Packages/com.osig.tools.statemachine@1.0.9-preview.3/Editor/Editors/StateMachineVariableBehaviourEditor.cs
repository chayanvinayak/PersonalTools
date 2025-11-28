// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using UnityEditor;
using UnityEditorInternal;

namespace OSIG.Tools.StateMachines {
  using StateData = StateMachineVariableBehaviour.StateData;
  using VariableType = StateMachineVariableBehaviour.VariableType;
  using DataAmount = StateMachineVariableBehaviour.DataAmount;

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateMachineVariableBehaviour))]
  public class StateMachineVariableBehaviourEditor : StateMachineReferenceBehaviourBaseEditor {

    private SerializedProperty _targetProp;
    private SerializedProperty _dataTypeProp;
    private SerializedProperty _varTypeProp;

    private ReorderableList _dataList;

    protected override void OnEnable() {
      base.OnEnable();

      var props = StateMachineVariableBehaviour.PropertyNames;

      _targetProp = serializedObject.FindProperty(StateMachineVariableBehaviour.TARGET_COMPONENT_PROPERTY_NAME);
      _dataTypeProp = serializedObject.FindProperty(props.DATA_AMOUNT);
      _varTypeProp = serializedObject.FindProperty(props.VARIABLE_TYPE);

      _dataList = new ReorderableList(serializedObject,
                                      serializedObject.FindProperty(props.VARIABLE_DATA),
                                      draggable: true,
                                      displayHeader: true,
                                      displayAddButton: true,
                                      displayRemoveButton: true);
      _dataList.drawHeaderCallback = DrawHeader;
      _dataList.elementHeightCallback = ElementHeightCallback;
      _dataList.drawElementCallback = DrawElement;
      _dataList.onAddCallback = OnAddElement;

      Func<DataAmount, bool> ShowForData = t => {
        return _dataTypeProp.intValue == (int)t;
      };

      Func<VariableType, bool> ShowForVar = t => {
        return _varTypeProp.intValue == (int)t;
      };

      Conditional(props.GLOBAL_VARIABLE,
                  showIf: true,
                  props.GLOBAL_VARIABLE_NAME);

      Draw(props.REFERENCE_STATE, s => {
        if (ShowForData(DataAmount.BinaryValue)) {
          EditorGUILayout.PropertyField(s);
        }
      });

      Draw(props.INCLUDE_CHILDREN_STATES, p => {
        if (ShowForData(DataAmount.BinaryValue) && StateUtils.AnyStateHasChildren(StateRef.Context)) {
          EditorGUILayout.PropertyField(p);
        }
      });

      Draw(props.IN_REFERENCE_STATE, p => {
        if (ShowForData(DataAmount.BinaryValue)) {
          DrawStateData(p);
        }
      });

      Draw(props.NOT_IN_REFERENCE_STATE, p => {
        if (ShowForData(DataAmount.BinaryValue)) {
          DrawStateData(p);
        }
      });

      Draw(props.VARIABLE_DATA, p => {
        if (ShowForData(DataAmount.MultiValue)) {
          _dataList.DoLayoutList();
        }
      });

      void DrawFor(string name, VariableType type) {
        Draw(name, p => {
          if (ShowForVar(type)) {
            EditorGUILayout.PropertyField(p);
          }
        });
      }

      DrawFor(props.BOOL_EVENT, VariableType.Bool);
      DrawFor(props.INT_EVENT, VariableType.Int);
      DrawFor(props.FLOAT_EVENT, VariableType.Float);
      DrawFor(props.VECTOR2_EVENT, VariableType.Vector2);
      DrawFor(props.VECTOR3_EVENT, VariableType.Vector3);
      DrawFor(props.VECTOR4_EVENT, VariableType.Vector4);
      DrawFor(props.COLOR_EVENT, VariableType.Color);
      DrawFor(props.STRING_EVENT, VariableType.String);

      DrawFor(props.MATERIAL_EVENT, VariableType.Material);
      DrawFor(props.TEXTURE_EVENT, VariableType.Texture);
      DrawFor(props.SPRITE_EVENT, VariableType.Sprite);
    }

    private void DrawHeader(Rect rect) {
      EditorGUI.LabelField(rect, "Variable Data");

      if (StateRef.Context != null) {
        var content = new GUIContent("Auto-Populate", "Auto-fills the state list with all of the states that are found in the target machine.");
        var size = GUI.skin.button.CalcSize(content);

        Rect buttonRect = rect;
        buttonRect.width = size.x;
        buttonRect.x = rect.xMax - buttonRect.width;

        if (GUI.Button(buttonRect, content)) {
          for (int i = 0; i < StateRef.Context.StateCount; i++) {
            string name = StateRef.Context.GetStateName(i);

            bool alreadyExists = false;
            for (int j = 0; j < _dataList.serializedProperty.arraySize; j++) {
              var elementProp = _dataList.serializedProperty.GetArrayElementAtIndex(j);
              var nameProp = elementProp.FindPropertyRelative(nameof(StateData.StateName));
              if (nameProp.stringValue == name) {
                alreadyExists = true;
                break;
              }
            }

            if (alreadyExists) {
              continue;
            }

            int insertIndex = _dataList.serializedProperty.arraySize;
            _dataList.serializedProperty.InsertArrayElementAtIndex(insertIndex);
            var newElement = _dataList.serializedProperty.GetArrayElementAtIndex(insertIndex);

            var newName = newElement.FindPropertyRelative(nameof(StateData.StateName));
            newName.stringValue = name;

            //Set default color to white!
            var color = newElement.FindPropertyRelative(nameof(StateData.ColorValue));
            color.colorValue = Color.white;
          }
        }
      }
    }

    private float ElementHeightCallback(int index) {
      var elementProp = _dataList.serializedProperty.GetArrayElementAtIndex(index);
      var dataProp = elementProp.FindPropertyRelative(GetValueName());

      return EditorGUIUtility.singleLineHeight +
             EditorGUI.GetPropertyHeight(dataProp, includeChildren: true);
    }

    private void DrawElement(Rect rect, int index, bool isActive, bool isFocused) {
      var elementProp = _dataList.serializedProperty.GetArrayElementAtIndex(index);
      var nameProp = elementProp.FindPropertyRelative(nameof(StateData.StateName));
      var dataProp = elementProp.FindPropertyRelative(GetValueName());

      rect.height = EditorGUIUtility.singleLineHeight;
      EditorGUI.PropertyField(rect, nameProp);

      rect.y += rect.height;
      rect.height = EditorGUI.GetPropertyHeight(dataProp, includeChildren: true);
      EditorGUI.PropertyField(rect, dataProp, includeChildren: true);
    }

    private void DrawStateData(SerializedProperty p) {
      EditorGUILayout.PropertyField(p.FindPropertyRelative(GetValueName()), new GUIContent(p.displayName), includeChildren: true);
    }

    private void OnAddElement(ReorderableList list) {
      int newIndex = list.serializedProperty.arraySize;
      list.serializedProperty.InsertArrayElementAtIndex(newIndex);
      var newProp = list.serializedProperty.GetArrayElementAtIndex(newIndex);

      var colorProp = newProp.FindPropertyRelative(nameof(StateMachineVariableBehaviour.StateData.ColorValue));
      colorProp.colorValue = Color.white;
    }

    private string GetValueName() {
      switch ((VariableType)_varTypeProp.intValue) {
        default:
        case VariableType.Bool: return nameof(StateData.BoolValue);
        case VariableType.Int: return nameof(StateData.IntValue);
        case VariableType.Float: return nameof(StateData.FloatValue);
        case VariableType.Vector2: return nameof(StateData.Vector2Value);
        case VariableType.Vector3: return nameof(StateData.Vector3Value);
        case VariableType.Vector4: return nameof(StateData.Vector4Value);
        case VariableType.Color: return nameof(StateData.ColorValue);
        case VariableType.String: return nameof(StateData.StringValue);

        case VariableType.Material: return nameof(StateData.MaterialValue);
        case VariableType.Texture: return nameof(StateData.TextureValue);
        case VariableType.Sprite: return nameof(StateData.SpriteValue);
      }
    }
  }
}

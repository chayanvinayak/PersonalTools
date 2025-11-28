// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(StateRef))]
  public class StateRefPropertyDrawer : PropertyDrawer {

    private string[] _rawContent;
    private GUIContent[] _parsedContent;

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      if (StateRef.Context == null) {
        return;
      }

      var idProp = property.FindPropertyRelative(nameof(StateRef.Id));

      bool needToReParseContent = false;
      if (_rawContent == null || _rawContent.Length != StateRef.Context.StateCount) {
        _rawContent = new string[StateRef.Context.StateCount];
        needToReParseContent = true;
      }
      int selectedIndex = -1;
      for (int i = 0; i < StateRef.Context.StateCount; i++) {
        if (idProp.intValue == StateRef.Context.GetStateId(i)) {
          selectedIndex = i;
        }
        if (_rawContent[i] != StateRef.Context.GetStateName(i)) {
          _rawContent[i] = StateRef.Context.GetStateName(i);
          needToReParseContent = true;
        }
      }

      if (needToReParseContent) {
        if (_parsedContent == null || _parsedContent.Length != _rawContent.Length) {
          _parsedContent = new GUIContent[_rawContent.Length];
        }

        for (int i = 0; i < _rawContent.Length; i++) {
          if (_parsedContent[i] == null) {
            _parsedContent[i] = new GUIContent();
          }

          _parsedContent[i].text = StateUtils.GetFlatDisplayString(_rawContent[i]);
        }
      }

      EditorGUI.BeginProperty(rect, label, property);
      int newIndex = EditorGUI.Popup(rect, label, selectedIndex, _parsedContent);
      EditorGUI.EndProperty();

      if (newIndex != selectedIndex) {
        idProp.intValue = StateRef.Context.GetStateId(newIndex);
      }
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return StateRef.Context == null ? 0 : EditorGUIUtility.singleLineHeight;
    }
  }
}

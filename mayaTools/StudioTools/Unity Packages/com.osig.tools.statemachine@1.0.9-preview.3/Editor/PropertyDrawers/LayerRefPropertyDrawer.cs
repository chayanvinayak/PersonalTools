// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(LayerRef))]
  public class LayerRefPropertyDrawer : PropertyDrawer {

    private GUIContent[] _dropdownContent;

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      if (LayerRef.Context == null || LayerRef.Context.LayerCount <= 1) {
        return;
      }

      var idProp = property.FindPropertyRelative(nameof(LayerRef.Id));

      int selectedIndex = 0;
      if (_dropdownContent == null || _dropdownContent.Length != LayerRef.Context.LayerCount) {
        _dropdownContent = new GUIContent[LayerRef.Context.LayerCount];
      }
      for (int i = 0; i < LayerRef.Context.LayerCount; i++) {
        if (idProp.intValue == LayerRef.Context.GetLayerId(i)) {
          selectedIndex = i;
        }
        if (_dropdownContent[i]?.text != LayerRef.Context.GetLayerName(i)) {
          _dropdownContent[i] = new GUIContent(LayerRef.Context.GetLayerName(i));
        }
      }

      int newIndex = EditorGUI.Popup(rect, label, selectedIndex, _dropdownContent);

      if (newIndex != selectedIndex) {
        idProp.intValue = LayerRef.Context.GetLayerId(newIndex);
      }
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return LayerRef.Context == null || LayerRef.Context.LayerCount <= 1 ? 0 : EditorGUIUtility.singleLineHeight;
    }
  }
}

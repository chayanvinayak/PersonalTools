// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(PrefabVariantAnimator.VariantData))]
  public class PrefabVariantDataPropertyDrawer : PropertyDrawer {

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      var variantProp = property.FindPropertyRelative(nameof(PrefabVariantAnimator.VariantData.Variant));
      EditorGUI.PropertyField(rect, variantProp);
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return EditorGUIUtility.singleLineHeight;
    }
  }
}

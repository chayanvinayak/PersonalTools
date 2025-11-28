// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using UnityEngine;
using UnityEngine.Assertions;
using UnityEditor;

public static class MinMaxSlider {

  public static void DrawLayout(SerializedProperty min, SerializedProperty max, float minRange, float maxRange, bool showMinMaxValues = true) {
    DrawLayout(null, min, max, minRange, maxRange, showMinMaxValues);
  }

  public static void DrawLayout(GUIContent label, SerializedProperty min, SerializedProperty max, float minRange, float maxRange, bool showMinMaxValues = true) {
    Rect rect = GUILayoutUtility.GetRect(0.0f, EditorGUIUtility.singleLineHeight);
    Draw(rect, label, min, max, minRange, maxRange, showMinMaxValues);
  }

  public static void Draw(Rect rect, SerializedProperty min, SerializedProperty max, float minRange, float maxRange, bool showMinMaxValues = true) {
    Draw(rect, null, min, max, minRange, maxRange, showMinMaxValues);
  }

  public static void Draw(Rect rect, GUIContent label, SerializedProperty min, SerializedProperty max, float minRange, float maxRange, bool showMinMaxValues = true) {
    const float VALUE_WIDTH = 50;
    const float VALUE_PADDING = 8;

    Assert.AreEqual(min.propertyType, max.propertyType, "Can only use DrawMinMax with min and max properties with the same type.");
    Assert.IsTrue(min.propertyType == SerializedPropertyType.Integer ||
                  min.propertyType == SerializedPropertyType.Float, "Can only use DrawMinMax with property types that are float or int.");

    bool isInt = min.propertyType == SerializedPropertyType.Integer;

    Rect labelRect, minRect, sliderRect, maxRect;
    {
      labelRect = rect;
      labelRect.width = label == null ? 0 : EditorGUIUtility.labelWidth;

      minRect = rect;
      minRect.x = labelRect.xMax;
      minRect.width = VALUE_WIDTH;

      sliderRect = rect;
      sliderRect.x = minRect.xMax + VALUE_PADDING;
      sliderRect.width = rect.width - labelRect.width - (VALUE_PADDING + VALUE_WIDTH) * 2;

      maxRect = rect;
      maxRect.x = sliderRect.xMax + VALUE_PADDING;
      maxRect.width = VALUE_WIDTH;
    }

    float minValue, maxValue;
    if (min.hasMultipleDifferentValues || max.hasMultipleDifferentValues) {
      minValue = minRange;
      maxValue = maxRange;
      EditorGUI.showMixedValue = true;
    } else {
      if (isInt) {
        minValue = min.intValue;
        maxValue = max.intValue;
      } else {
        minValue = min.floatValue;
        maxValue = max.floatValue;
      }
    }

    using (var overallCheck = new EditorGUI.ChangeCheckScope()) {
      if (label != null) {
        EditorGUI.LabelField(labelRect, label);
      }

      using (var minCheck = new EditorGUI.ChangeCheckScope()) {
        if (isInt) {
          minValue = EditorGUI.DelayedIntField(minRect, Mathf.RoundToInt(minValue));
        } else {
          minValue = EditorGUI.DelayedFloatField(minRect, minValue);
        }
        if (minCheck.changed) {
          if (maxValue < minValue) {
            maxValue = minValue;
          }
        }
      }

      EditorGUI.MinMaxSlider(sliderRect, ref minValue, ref maxValue, minRange, maxRange);

      using (var maxCheck = new EditorGUI.ChangeCheckScope()) {
        if (isInt) {
          maxValue = EditorGUI.DelayedIntField(maxRect, Mathf.RoundToInt(maxValue));
        } else {
          maxValue = EditorGUI.DelayedFloatField(maxRect, maxValue);
        }
        if (maxCheck.changed) {
          if (minValue > maxValue) {
            minValue = maxValue;
          }
        }
      }

      if (overallCheck.changed) {
        if (isInt) {
          min.intValue = Mathf.RoundToInt(minValue);
          max.intValue = Mathf.RoundToInt(maxValue);
        } else {
          min.floatValue = minValue;
          max.floatValue = maxValue;
        }
      }
    }

    EditorGUI.showMixedValue = false;
  }
}
#endif

using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

[CustomPropertyDrawer(typeof(BezierAnimationCurve))]
public class BezierAnimationCurvePropertyDrawer : PropertyDrawer {

  private const float CONTROL_POINT_LABEL_WIDTH = 32;
  private const float EXPANDED_CURVE_HEIGHT = 3; //in lines not pixels

  private SerializedProperty _p1Prop;
  private SerializedProperty _p2Prop;
  private SerializedProperty _presetProp;
  private SerializedProperty _curveProp;

  public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
    if (property.isExpanded) {
      //1 for preset
      //X for curve
      //2 for control points
      return EditorGUIUtility.singleLineHeight * (1 + EXPANDED_CURVE_HEIGHT + 2);
    } else {
      //1 for preset
      //1 for curve
      return EditorGUIUtility.singleLineHeight * 2;
    }
  }

  public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
    _p1Prop = property.FindPropertyRelative("_p1");
    _p2Prop = property.FindPropertyRelative("_p2");
    _presetProp = property.FindPropertyRelative("_preset");
    _curveProp = property.FindPropertyRelative("_animationCurve");

    var headerRect = position;
    headerRect.height = EditorGUIUtility.singleLineHeight;
    headerRect.width = EditorGUIUtility.labelWidth;
    EditorGUI.PropertyField(headerRect, property, label, includeChildren: false);

    var contentRect = position;
    contentRect.x += EditorGUIUtility.labelWidth;
    contentRect.width -= EditorGUIUtility.labelWidth;
    contentRect.height = EditorGUIUtility.singleLineHeight;

    var curveRect = contentRect;
    curveRect.y += EditorGUIUtility.singleLineHeight;
    curveRect.height = EditorGUIUtility.singleLineHeight * (property.isExpanded ? EXPANDED_CURVE_HEIGHT : 1);

    var controlA = curveRect;
    controlA.y += curveRect.height;
    controlA.height = EditorGUIUtility.singleLineHeight;

    var controlB = controlA;
    controlB.y += controlA.height;

    var prevIndent = EditorGUI.indentLevel;
    EditorGUI.indentLevel = 0;
    DrawPreset(contentRect);
    DrawCurve(curveRect);

    if (property.isExpanded) {
      DrawControlPoints(controlA, controlB);
    }

    EditorGUI.indentLevel = prevIndent;
  }

  private void DrawPreset(Rect presetRect) {
    using (var check = new EditorGUI.ChangeCheckScope()) {
      EditorGUI.PropertyField(presetRect, _presetProp, GUIContent.none);

      if (check.changed && _presetProp.intValue != (int)(AnimationCurvePresets.Preset.Custom)) {
        AnimationCurvePresets.BezierPresets.TryGetValue((AnimationCurvePresets.Preset)_presetProp.intValue, out Vector2[] v);
        if (v == null) {
          v = new Vector2[] { Vector2.zero, Vector2.zero };
        }

        _p1Prop.vector2Value = v[0];
        _p2Prop.vector2Value = v[1];

        AnimationCurve c = new AnimationCurve();
        AnimationCurveUtils.BezierToAnimationCurve(ref c, _p1Prop.vector2Value, _p2Prop.vector2Value);
        _curveProp.animationCurveValue = c;
      }
    }
  }

  private void DrawCurve(Rect curveRect) {
    using (var check = new EditorGUI.ChangeCheckScope()) {
      EditorGUI.CurveField(curveRect, _curveProp, Color.green, new Rect(0, 0, 1, 1), GUIContent.none);

      if (check.changed) {
        _presetProp.intValue = (int)(AnimationCurvePresets.Preset.Custom);

        AnimationCurveUtils.AnimationCurveToBezier(_curveProp.animationCurveValue, out Vector2 p1, out Vector2 p2);
        _p1Prop.vector2Value = p1;
        _p2Prop.vector2Value = p2;
      }
    }
  }

  private void DrawControlPoints(Rect rowA, Rect rowB) {
    using (var check = new EditorGUI.ChangeCheckScope()) {
      void DrawControlPoint(Rect rect, SerializedProperty property, GUIContent label) {
        using (new EditorGUI.PropertyScope(rect, label, property)) {
          Rect labelRect = rect;
          labelRect.width = CONTROL_POINT_LABEL_WIDTH;

          Rect contentRect = rect;
          contentRect.x += labelRect.width;
          contentRect.width -= labelRect.width;

          EditorGUI.LabelField(labelRect, label);
          EditorGUI.PropertyField(contentRect, property, GUIContent.none);
        }
      }

      DrawControlPoint(rowA, _p1Prop, new GUIContent("P1"));
      DrawControlPoint(rowB, _p2Prop, new GUIContent("P2"));

      if (check.changed) {
        _presetProp.intValue = (int)(AnimationCurvePresets.Preset.Custom);
        AnimationCurve c = new AnimationCurve();
        AnimationCurveUtils.BezierToAnimationCurve(ref c, _p1Prop.vector2Value, _p2Prop.vector2Value);
        _curveProp.animationCurveValue = c;
      }
    }
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Layout {
  using Units;
  using UnityEngine.Serialization;
  using Internals;

  [Serializable]
  public struct OCLayoutPadding : IAttachStruct {

    public static readonly OCLayoutPadding Default;

    static OCLayoutPadding() {
      Default = new OCLayoutPadding() {
        X = Axis.X,
        Y = Axis.Y,
        Z = Axis.Z
      };
    }

    public PaddingType Type;

    public Axis X, Y, Z;

    public bool IsAbsolute {
      get {
        return Type == PaddingType.Absolute;
      }
    }

    public Axis this[int axis] {
      get {
        switch (axis) {
          case 0:
            return X;
          case 1:
            return Y;
          case 2:
            return Z;
          default:
            throw new Exception();
        }
      }
    }

    public Vector3 CalcEnclosingSize<T>(T context, Vector3 innerSize) where T : IOCUnitsContext {
      Vector3 size;
      size.x = X.CalcEnclosingSize(context, IsAbsolute, innerSize.x);
      size.y = Y.CalcEnclosingSize(context, IsAbsolute, innerSize.y);
      size.z = Z.CalcEnclosingSize(context, IsAbsolute, innerSize.z);
      return size;
    }

    public Vector3 CalcProposedSize<T>(T context, Vector3 proposed, Vector3 min, Vector3 max) where T : IOCUnitsContext {
      Vector3 result;
      result.x = X.CalcProposedSize(context, IsAbsolute, proposed.x, min.x, max.x);
      result.y = Y.CalcProposedSize(context, IsAbsolute, proposed.y, min.y, max.y);
      result.z = Z.CalcProposedSize(context, IsAbsolute, proposed.z, min.z, max.z);
      return result;
    }

    public void ApplyLayout<T>(T context, ref Vector3 position, ref Vector3 min, ref Vector3 max, Vector3 innerSize) where T : IOCUnitsContext {
      X.ApplyLayout(context, IsAbsolute, ref position.x, ref min.x, ref max.x, innerSize.x);
      Y.ApplyLayout(context, IsAbsolute, ref position.y, ref min.y, ref max.y, innerSize.y);
      Z.ApplyLayout(context, IsAbsolute, ref position.z, ref min.z, ref max.z, innerSize.z);
    }

    public enum Alignment {
      Center,
      CenterFill,
      NegIn,
      NegOut,
      PosIn,
      PosOut
    }

    public enum PaddingType {
      Relative,
      Absolute
    }

    [Serializable]
    public struct Axis {
      public const string PaddingNegPropertyName = nameof(_paddingNeg);
      public const string PaddingPosPropertyName = nameof(_paddingPos);
      public const string AlignmentPropertyName = nameof(_alignment);
      public const string OffsetPropertyName = nameof(_offset);
      public const string PivotPropertyName = nameof(_pivot);

      public static readonly Axis X;
      public static readonly Axis Y;
      public static readonly Axis Z;

      static Axis() {
        X = new Axis() { _alignment = OCLayoutPadding.Alignment.Center, _pivot = 0.5f };
        Y = new Axis() { _alignment = OCLayoutPadding.Alignment.Center, _pivot = 0.5f };
        Z = new Axis() { _alignment = OCLayoutPadding.Alignment.Center, _pivot = 0.5f };
      }

      [SerializeField]
      [FormerlySerializedAs("PaddingNeg")]
      private OCValue _paddingNeg;
      public OCValue PaddingNeg {
        get {
          return _paddingNeg;
        }
        set {
          _paddingNeg = value;
        }
      }

      [SerializeField]
      [FormerlySerializedAs("PaddingPos")]
      private OCValue _paddingPos;
      public OCValue PaddingPos {
        get {
          return _paddingPos;
        }
        set {
          _paddingPos = value;
        }
      }

      [SerializeField]
      private OCValue _offset;
      public OCValue Offset {
        get {
          return _offset;
        }
        set {
          _offset = value;
        }
      }

      [SerializeField]
      private float _pivot;
      public float Pivot {
        get {
          return _pivot;
        }
        set {
          _pivot = value;
        }
      }

      [SerializeField]
      [FormerlySerializedAs("Alignment")]
      private Alignment _alignment;
      public Alignment Alignment {
        get {
          return _alignment;
        }
        set {
          _alignment = value;
        }
      }

      public float CalcProposedSize<T>(T ctx, bool absolute, float proposed, float min, float max) where T : IOCUnitsContext {
        if (absolute) {
          return max;
        } else {
          switch (_alignment) {
            case Alignment.Center:
            case Alignment.NegIn:
            case Alignment.PosIn:
              return Mathf.Max(min, Mathf.Min(proposed - _paddingNeg.GetMeters(ctx) - _paddingPos.GetMeters(ctx), max));
            case Alignment.CenterFill:
              return Mathf.Max(min, proposed - _paddingNeg.GetMeters(ctx) - _paddingPos.GetMeters(ctx));
            case Alignment.NegOut:
            case Alignment.PosOut:
              return max;
            default:
              throw new InvalidOperationException();
          }
        }
      }

      public float CalcEnclosingSize<T>(T ctx, bool absolute, float innerSize) where T : IOCUnitsContext {
        if (absolute) {
          return 0;
        } else {
          switch (_alignment) {
            case Alignment.Center:
            case Alignment.CenterFill:
            case Alignment.NegIn:
            case Alignment.PosIn:
              return innerSize + _paddingNeg.GetMeters(ctx) + _paddingPos.GetMeters(ctx);
            case Alignment.NegOut:
            case Alignment.PosOut:
              return 0;
            default:
              throw new InvalidOperationException();
          }
        }
      }

      public void ApplyLayout<T>(T ctx, bool absolute, ref float position, ref float min, ref float max, float innerSize) where T : IOCUnitsContext {
        if (absolute) {
          switch (_alignment) {
            case Alignment.Center:
            case Alignment.CenterFill:
              position += _offset.GetMeters(ctx);
              break;
            case Alignment.NegIn:
            case Alignment.NegOut:
              position += min + _offset.GetMeters(ctx);
              break;
            case Alignment.PosIn:
            case Alignment.PosOut:
              position += max + _offset.GetMeters(ctx);
              break;
            default:
              throw new InvalidOperationException();
          }

          min = position - innerSize * _pivot;
          max = position + innerSize * (1 - _pivot);
        } else {
          switch (_alignment) {
            case Alignment.Center:
              float paddedCenter = ((min + _paddingNeg.GetMeters(ctx)) + (max - _paddingPos.GetMeters(ctx))) * 0.5f;
              min = paddedCenter - innerSize * 0.5f;
              max = paddedCenter + innerSize * 0.5f;
              break;
            case Alignment.CenterFill:
              min += _paddingNeg.GetMeters(ctx);
              max -= _paddingPos.GetMeters(ctx);
              break;
            case Alignment.NegIn:
              min += _paddingNeg.GetMeters(ctx);
              max = min + innerSize;
              break;
            case Alignment.NegOut:
              min -= innerSize + _paddingPos.GetMeters(ctx);
              max = min + innerSize;
              break;
            case Alignment.PosIn:
              max -= _paddingPos.GetMeters(ctx);
              min = max - innerSize;
              break;
            case Alignment.PosOut:
              max += innerSize + _paddingNeg.GetMeters(ctx);
              min = max - innerSize;
              break;
            default:
              throw new InvalidOperationException();
          }

          position = (max + min) * 0.5f;
        }
      }
    }

#if UNITY_EDITOR
    [CustomPropertyDrawer(typeof(OCLayoutPadding))]
    public class Drawer : PropertyDrawer {
      private static GUIContent[][] RelativeAlignmentOptions;
      private static GUIContent[][] AbsoluteAlignmentOptions;
      private static GUIContent[] AxisLabels;

      static Drawer() {
        void GenerateAlignmentContent(string negPrefix, string posPrefix, out GUIContent[] relativeContent, out GUIContent[] absoluteContent) {
          relativeContent = new string[] { "Center", "Center Fill", negPrefix + " In", negPrefix + " Out", posPrefix + " In", posPrefix + " Out" }.
                            Select(s => new GUIContent(s)).
                            ToArray();
          absoluteContent = new string[] { "Center", negPrefix, posPrefix }.
                            Select(s => new GUIContent(s)).
                            ToArray();
        }

        GenerateAlignmentContent("Left", "Right", out GUIContent[] xRelativeAlignments, out GUIContent[] xAbsoluteAlignments);
        GenerateAlignmentContent("Bottom", "Top", out GUIContent[] yRelativeAlignments, out GUIContent[] yAbsoluteAlignments);
        GenerateAlignmentContent("Front", "Back", out GUIContent[] zRelativeAlignments, out GUIContent[] zAbsoluteAlignments);

        RelativeAlignmentOptions = new GUIContent[][] {
                    xRelativeAlignments,
                    yRelativeAlignments,
                    zRelativeAlignments
                };

        AbsoluteAlignmentOptions = new GUIContent[][] {
                    xAbsoluteAlignments,
                    yAbsoluteAlignments,
                    zAbsoluteAlignments
                };

        AxisLabels = new GUIContent[] {
                    new GUIContent("X"),
                    new GUIContent("Y"),
                    new GUIContent("Z")
                };
      }

      public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
        var typeProp = property.FindPropertyRelative(nameof(Type));
        var xPaddingProp = property.FindPropertyRelative(nameof(X));
        var yPaddingProp = property.FindPropertyRelative(nameof(Y));
        var zPaddingProp = property.FindPropertyRelative(nameof(Z));

        Rect typeRect = position;
        typeRect.height = EditorGUIUtility.singleLineHeight;

        Rect xRect = typeRect;
        xRect.y += xRect.height;

        Rect yRect = xRect;
        yRect.y += yRect.height;

        Rect zRect = yRect;
        zRect.y += zRect.height;

        typeRect.width /= 3;
        EditorGUIUtility.labelWidth = 15;
        EditorGUI.PropertyField(typeRect, typeProp, new GUIContent(" "));

        if (typeProp.hasMultipleDifferentValues) {
          Rect notifRect = position;
          notifRect.x += 15;
          notifRect.y += EditorGUIUtility.singleLineHeight;
          notifRect.width -= 15;
          notifRect.height -= EditorGUIUtility.singleLineHeight;

          EditorGUI.HelpBox(notifRect, "Cannot edit multiple attach data instances if they have different modes", MessageType.Info);
          return;
        }

        PaddingType paddingType = (PaddingType)typeProp.intValue;
        switch (paddingType) {
          case PaddingType.Relative:
            DrawAlignment(xRect, xPaddingProp, 0, isAbsolute: false);
            DrawAlignment(yRect, yPaddingProp, 1, isAbsolute: false);
            DrawAlignment(zRect, zPaddingProp, 2, isAbsolute: false);

            DrawPadding(xRect, xPaddingProp, "Left", "Right");
            DrawPadding(yRect, yPaddingProp, "Bottom", "Top");
            DrawPadding(zRect, zPaddingProp, "Front", "Back");
            break;
          case PaddingType.Absolute:
            DrawAlignment(xRect, xPaddingProp, 0, isAbsolute: true);
            DrawAlignment(yRect, yPaddingProp, 1, isAbsolute: true);
            DrawAlignment(zRect, zPaddingProp, 2, isAbsolute: true);

            DrawOffset(xRect, xPaddingProp);
            DrawOffset(yRect, yPaddingProp);
            DrawOffset(zRect, zPaddingProp);

            DrawPivot(xRect, xPaddingProp);
            DrawPivot(yRect, yPaddingProp);
            DrawPivot(zRect, zPaddingProp);
            break;
        }
      }

      public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
        return EditorGUIUtility.singleLineHeight * 4;
      }

      private static void DrawAlignment(Rect rect, SerializedProperty property, int axis, bool isAbsolute) {
        var alignmentProp = property.FindPropertyRelative(Axis.AlignmentPropertyName);
        var content = new GUIContent(AxisLabels[axis]);

        rect.width /= 3;

        using (var check = new EditorGUI.ChangeCheckScope()) {
          EditorGUIUtility.labelWidth = 15;

          if (alignmentProp.hasMultipleDifferentValues) {
            EditorGUI.showMixedValue = true;
          }

          int newAlignment;

          using (new EditorGUI.PropertyScope(rect, content, alignmentProp)) {
            int contentIndex = alignmentProp.intValue;
            GUIContent[] contentOptions = RelativeAlignmentOptions[axis];
            if (isAbsolute) {
              contentIndex /= 2;
              contentOptions = AbsoluteAlignmentOptions[axis];
            }

            newAlignment = EditorGUI.Popup(rect, content, contentIndex, contentOptions);
            if (isAbsolute) {
              newAlignment *= 2;
            }
          }

          EditorGUI.showMixedValue = false;

          if (check.changed) {
            alignmentProp.intValue = newAlignment;
          }
        }
      }

      private static void DrawPadding(Rect rect, SerializedProperty property, string negLabel, string posLabel) {
        var negProp = property.FindPropertyRelative(Axis.PaddingNegPropertyName);
        var posProp = property.FindPropertyRelative(Axis.PaddingPosPropertyName);
        var offsetProp = property.FindPropertyRelative(Axis.OffsetPropertyName);

        Rect leftRect = rect;
        leftRect.width /= 3;
        leftRect.x += leftRect.width;

        Rect rightRect = rect;
        rightRect.width /= 3;
        rightRect.x += rightRect.width * 2;

        DrawPaddingValue(leftRect, negProp, negLabel, negProp, posProp, offsetProp);
        DrawPaddingValue(rightRect, posProp, posLabel, negProp, posProp, offsetProp);
      }

      private static void DrawPaddingValue(Rect rect, SerializedProperty prop, string label, params SerializedProperty[] group) {
        var content = new GUIContent(label);
        CreatePaddingLabel(ref rect, content);
        OCValue.Drawer.DrawProperty(rect, prop, content, group);
      }

      private static void DrawOffset(Rect rect, SerializedProperty property) {
        var negProp = property.FindPropertyRelative(Axis.PaddingNegPropertyName);
        var posProp = property.FindPropertyRelative(Axis.PaddingPosPropertyName);
        var offsetProp = property.FindPropertyRelative(Axis.OffsetPropertyName);
        var pivotProp = property.FindPropertyRelative(Axis.PivotPropertyName);

        Rect leftRect = rect;
        leftRect.width /= 3;
        leftRect.x += leftRect.width;

        DrawPaddingValue(leftRect, offsetProp, "Offset", negProp, posProp, offsetProp);
      }

      private static void DrawPivot(Rect rect, SerializedProperty property) {
        var pivotProp = property.FindPropertyRelative(Axis.PivotPropertyName);

        Rect rightRect = rect;
        rightRect.width /= 3;
        rightRect.x += rightRect.width * 2;

        var content = new GUIContent("Pivot");

        CreatePaddingLabel(ref rightRect, content);
        EditorGUI.PropertyField(rightRect, pivotProp, content);
      }

      private static void CreatePaddingLabel(ref Rect rect, GUIContent content) {
        var size = EditorStyles.label.CalcSize(content);
        size.x += 7;
        EditorGUIUtility.labelWidth = size.x;
        float indent = 50 - size.x;
        rect.x += indent;
        rect.width -= indent;
      }
    }
#endif
  }
}

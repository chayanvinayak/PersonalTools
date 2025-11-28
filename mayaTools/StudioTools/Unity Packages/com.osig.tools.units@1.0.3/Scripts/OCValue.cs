using System;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Units {

  /// <summary>
  /// OCValue is a property that represents a measure of size in a unit-agnostic way.  It can
  /// measure size in meters, pixels, degrees, or other different ways.
  ///
  /// You can do basic math with OCUnits values, but the units of the two types must match up
  /// or else there will be a runtime error.  If you do math with an OCValue, and a regular float
  /// variable, it will operate as though the regular float is measured in the same units as the
  /// OCValue.  So for example an OCValue that measures 4 pixels, added to 1.0f will result in an
  /// OCValue which measures 5 pixels.
  /// 
  /// There is only one way to convert from OCValue into something usable (meters).  You will
  /// need to get an OCUnitsContext instance constructed from the same gameObject that the OCValue
  /// is stored on, and then use the ToMeters() method given that context.
  /// </summary>
  [Serializable]
  public struct OCValue : IEquatable<OCValue>, IComparable<OCValue> {
    public const string ValuePropertyName = nameof(_rawValue);
    public const string UnitsPropertyName = nameof(_units);

    #region STATIC API

    public static OCValue Min(OCValue a, OCValue b) {
      return new OCValue(Mathf.Min(a._rawValue, b._rawValue), sameUnitsOrThrow(a, b));
    }

    public static OCValue Min(float a, OCValue b) {
      return new OCValue(Mathf.Min(a, b._rawValue), b._units);
    }

    public static OCValue Min(OCValue a, float b) {
      return new OCValue(Mathf.Min(a._rawValue, b), a._units);
    }

    public static OCValue Max(OCValue a, OCValue b) {
      return new OCValue(Mathf.Max(a._rawValue, b._rawValue), sameUnitsOrThrow(a, b));
    }

    public static OCValue Max(float a, OCValue b) {
      return new OCValue(Mathf.Max(a, b._rawValue), b._units);
    }

    public static OCValue Max(OCValue a, float b) {
      return new OCValue(Mathf.Max(a._rawValue, b), a._units);
    }

    public static bool TryParse(string text, out OCValue value, out string errorMessage) {
      errorMessage = null;

      if (text == null) {
        value = default;
        errorMessage = $"Could not parse OCValue because the string was null.";
        return false;
      }

      text = text.Trim().ToLower();

      int digitLength = 0;
      while (digitLength < text.Length) {
        char c = text[digitLength];
        if (char.IsDigit(c) || c == '.' || c == '-' || c == ',') {
          digitLength++;
        } else {
          break;
        }
      }

      string numericPart = text.Substring(0, digitLength);
      string suffix = text.Substring(digitLength).TrimStart();

      OCUnits units;
      switch (suffix) {
        case "meters":
        case "meter":
        case "m":
          units = OCUnits.Meters;
          break;
        case "pixels":
        case "pixel":
        case "px":
        case "":
          units = OCUnits.Pixels;
          break;
        case "degrees":
        case "degree":
        case "deg":
          units = OCUnits.Degrees;
          break;
        default:
          value = default;
          errorMessage = $"Could not parse {text} because the suffix {suffix} was not recognized as a valid suffix.";
          return false;
      }

      if (!float.TryParse(numericPart, out float rawValue)) {
        value = default;
        errorMessage = $"Could not parse {text} because {numericPart} is not a numeric value.";
        return false;
      }

      value = new OCValue(rawValue, units);
      return true;
    }

    public static bool TryParse(string text, out OCValue value) {
      return TryParse(text, out value, out _);
    }

    public static OCValue Parse(string text) {
      if (!TryParse(text, out OCValue value, out string errorMessage)) {
        throw new ArgumentException(errorMessage);
      }
      return value;
    }

    #endregion

    [SerializeField]
    private float _rawValue;

    [SerializeField]
    private OCUnits _units;

    /// <summary>
    /// The raw unit-free value of this OCValue.  Messing with this value
    /// can lead to incorrect results, so make sure you know what you are
    /// doing!
    /// </summary>
    public float RawValue {
      get {
        return _rawValue;
      }
      set {
        _rawValue = value;
      }
    }

    /// <summary>
    /// Represents the units that this OCValue is measured in.
    /// </summary>
    public OCUnits Units {
      get {
        return _units;
      }
      internal set {
        _units = value;
      }
    }

    /// <summary>
    /// Constructs a new OCValue given the raw magnitude, and the units that it should be measured
    /// using.
    /// </summary>
    public OCValue(float rawValue, OCUnits units) {
      _rawValue = rawValue;
      _units = units;
    }

    public OCValue(OCValue other) {
      _rawValue = other._rawValue;
      _units = other._units;
    }

    /// <summary>
    /// Sets the world-space size of this OCValue to equal the given value in meters, but
    /// keep the current unit measurement, whatever it is.
    /// </summary>
    public OCValue SetFromMeters<T>(T ctx, float meters) where T : IOCUnitsContext {
      _rawValue = new OCValue(meters, OCUnits.Meters).ConvertUnits(ctx, _units)._rawValue;
      return this;
    }

    /// <summary>
    /// Sets the world-space size of this OCValue to equal the given value in pixels, but
    /// keep the current unit measurement, whatever it is.
    /// </summary>
    public OCValue SetFromPixels<T>(T ctx, float pixels) where T : IOCUnitsContext {
      _rawValue = new OCValue(pixels, OCUnits.Pixels).ConvertUnits(ctx, _units)._rawValue;
      return this;
    }

    /// <summary>
    /// Sets the world-space size of this OCValue to equal the given value in degrees, but
    /// keep the current unit measurement, whatever it is.
    /// </summary>
    public OCValue SetFromDegrees<T>(T ctx, float degrees) where T : IOCUnitsContext {
      _rawValue = new OCValue(degrees, OCUnits.Degrees).ConvertUnits(ctx, _units)._rawValue;
      return this;
    }

    /// <summary>
    /// Given an OCValue, return a new OCValue with the same world-space size, but
    /// with the units of Pixels instead.
    /// </summary>
    public OCValue ToPixels<T>(T ctx) where T : IOCUnitsContext {
      return new OCValue(this).ConvertUnits(ctx, OCUnits.Pixels);
    }

    /// <summary>
    /// Given an OCValue, return a new OCValue with the same world-space size, but
    /// with the units of Meters instead.
    /// </summary>
    public OCValue ToMeters<T>(T ctx) where T : IOCUnitsContext {
      return new OCValue(this).ConvertUnits(ctx, OCUnits.Meters);
    }

    /// <summary>
    /// Given an OCValue, return a new OCValue with the same world-space size, but
    /// with the units of Degrees instead.
    /// </summary>
    public OCValue ToDegrees<T>(T ctx) where T : IOCUnitsContext {
      return new OCValue(this).ConvertUnits(ctx, OCUnits.Degrees);
    }

    /// <summary>
    /// Given an OCValue, return in meters a float that is the same world-space
    /// size given a specific context.
    /// </summary>
    public float GetMeters<T>(T ctx) where T : IOCUnitsContext {
      return ToMeters(ctx).RawValue;
    }

    /// <summary>
    /// Given an OCValue, return in pixels a float that is the same world-space
    /// size given a specific context.
    /// </summary>
    public float GetPixels<T>(T ctx) where T : IOCUnitsContext {
      return ToPixels(ctx).RawValue;
    }

    /// <summary>
    /// Given an OCValue, return in degrees a float that is the same world-space
    /// size given a specific context.
    /// </summary>
    public float GetDegrees<T>(T ctx) where T : IOCUnitsContext {
      return ToDegrees(ctx).RawValue;
    }

    /// <summary>
    /// Convert this OCValue to use a different unit measurement, while keeping the
    /// world-space measured size the same.
    /// </summary>
    public OCValue ConvertUnits<T>(T ctx, OCUnits toUnits) where T : IOCUnitsContext {
      _rawValue *= ctx.GetConversionRatio(_units);
      _units = toUnits;
      _rawValue /= ctx.GetConversionRatio(_units);
      return this;
    }

    public int CompareTo(OCValue other) {
      //We allow comparing OCValues with different units, otherwise
      //doing something like sorting a list of OCValues would be
      //impossible
      int unitCompare = _units.CompareTo(other._units);
      if (unitCompare != 0) {
        return unitCompare;
      }

      return _rawValue.CompareTo(other._rawValue);
    }

    public override bool Equals(object obj) {
      if (obj is OCValue) {
        return Equals((OCValue)obj);
      } else {
        return false;
      }
    }

    public bool Equals(OCValue other) {
      return _rawValue == other._rawValue &&
             _units == other._units;
    }

    public override int GetHashCode() {
      return (_units, _rawValue).GetHashCode();
    }

    public override string ToString() {
      return _rawValue + " " + _units.FullName();
    }

    public static OCValue operator +(OCValue a, OCValue b) {
      return new OCValue(a._rawValue + b._rawValue, sameUnitsOrThrow(a, b));
    }

    public static OCValue operator +(OCValue a, float b) {
      return new OCValue(a._rawValue + b, a._units);
    }

    public static OCValue operator +(float a, OCValue b) {
      return new OCValue(a + b._rawValue, b._units);
    }

    public static OCValue operator -(OCValue a, OCValue b) {
      return new OCValue(a._rawValue - b._rawValue, sameUnitsOrThrow(a, b));
    }

    public static OCValue operator -(OCValue a, float b) {
      return new OCValue(a._rawValue - b, a._units);
    }

    public static OCValue operator -(float a, OCValue b) {
      return new OCValue(a - b._rawValue, b._units);
    }

    public static OCValue operator -(OCValue a) {
      return new OCValue(-a._rawValue, a._units);
    }

    public static OCValue operator *(OCValue a, float b) {
      return new OCValue(a._rawValue * b, a._units);
    }

    public static OCValue operator *(float a, OCValue b) {
      return new OCValue(a * b._rawValue, b._units);
    }

    public static OCValue operator /(OCValue a, float b) {
      return new OCValue(a._rawValue / b, a._units);
    }

    public static bool operator <(OCValue a, OCValue b) {
      return a.CompareTo(b) < 0;
    }

    public static bool operator <(OCValue a, float b) {
      return a._rawValue < b;
    }

    public static bool operator <(float a, OCValue b) {
      return a < b._rawValue;
    }

    public static bool operator <=(OCValue a, OCValue b) {
      return a.CompareTo(b) <= 0;
    }

    public static bool operator <=(OCValue a, float b) {
      return a._rawValue <= b;
    }

    public static bool operator <=(float a, OCValue b) {
      return a <= b._rawValue;
    }

    public static bool operator >(OCValue a, OCValue b) {
      return a.CompareTo(b) > 0;
    }

    public static bool operator >(OCValue a, float b) {
      return a._rawValue > b;
    }

    public static bool operator >(float a, OCValue b) {
      return a > b._rawValue;
    }

    public static bool operator >=(OCValue a, OCValue b) {
      return a.CompareTo(b) >= 0;
    }

    public static bool operator >=(OCValue a, float b) {
      return a._rawValue >= b;
    }

    public static bool operator >=(float a, OCValue b) {
      return a >= b._rawValue;
    }

    public static bool operator ==(OCValue a, OCValue b) {
      return a.Equals(b);
    }

    public static bool operator !=(OCValue a, OCValue b) {
      return !a.Equals(b);
    }

    private static OCUnits sameUnitsOrThrow(OCValue a, OCValue b) {
      if (a._units != b._units) {
        throw new InvalidOperationException($"This operation requires both OCValue structs to have the same Units, but had {a._units} and {b._units}");
      }
      return a._units;
    }

#if UNITY_EDITOR
    [CustomPropertyDrawer(typeof(OCValue))]
    public class Drawer : PropertyDrawer {

      private static GUIStyle _abbreviationStyle;

      public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
        DrawProperty(position, property, label, property);
      }

      public static void DrawProperty(Rect position, SerializedProperty property, GUIContent label, params SerializedProperty[] group) {
        initStyle();

        var valueProp = property.FindPropertyRelative(OCValue.ValuePropertyName);
        var unitsProp = property.FindPropertyRelative(OCValue.UnitsPropertyName);

        GUIContent typeContent;
        if (!unitsProp.hasMultipleDifferentValues) {
          typeContent = ((OCUnits)unitsProp.intValue).GUIContent();
        } else {
          typeContent = new GUIContent("-", "Selected objects have multiple different unit types.");
        }

        Vector2 size = _abbreviationStyle.CalcSize(typeContent);
        Rect abbreviationRect = position;
        abbreviationRect.x = position.x + position.width - size.x;
        abbreviationRect.width = size.x;

        if (Event.current.type == EventType.MouseDown &&
            Event.current.button == 0 &&
            abbreviationRect.Contains(Event.current.mousePosition)) {

          //Clear keyboard control when we interact with the dropdown
          //This is to handle the case where we are currently editing the property
          //we are about to switch units for.  If we kept keyboard focus, it might
          //show a stale property until we clear keyboard focus
          GUIUtility.keyboardControl = 0;

          GenericMenu menu = new GenericMenu();
          foreach (var value in Enum.GetValues(typeof(OCUnits))) {
            OCUnits units = (OCUnits)value;
            menu.AddItem(new GUIContent(units.FullName()),
                         on: (!unitsProp.hasMultipleDifferentValues && unitsProp.intValue == (int)units),
                         () => {
                           foreach (var prop in group) {
                             OCUnitsConversionHelper.ConvertProperty(prop, units);
                           }
                         });
          }
          Event.current.Use();

          menu.ShowAsContext();

          property.serializedObject.Update();
        }

        EditorGUI.PropertyField(position, valueProp, label);
        GUI.Label(abbreviationRect, typeContent, _abbreviationStyle);
      }

      public static void DrawProperty(Rect position, OCValue toDraw, GUIContent label, OCUnitsContext ctx, Action<OCValue> setter) {
        initStyle();

        GUIContent typeContent = toDraw.Units.GUIContent();

        Vector2 size = _abbreviationStyle.CalcSize(typeContent);
        Rect abbreviationRect = position;
        abbreviationRect.x = position.x + position.width - size.x;
        abbreviationRect.width = size.x;

        if (Event.current.type == EventType.MouseDown &&
            Event.current.button == 0 &&
            abbreviationRect.Contains(Event.current.mousePosition)) {
          GenericMenu menu = new GenericMenu();
          foreach (var value in Enum.GetValues(typeof(OCUnits))) {
            OCUnits units = (OCUnits)value;
            menu.AddItem(new GUIContent(units.FullName()),
                         on: toDraw.Units == units,
                         () => {
                           setter(toDraw.ConvertUnits(ctx, units));
                         });
          }
          Event.current.Use();
          menu.ShowAsContext();
        }

        toDraw.RawValue = EditorGUI.FloatField(position, label, toDraw.RawValue);
        GUI.Label(abbreviationRect, typeContent, _abbreviationStyle);

        setter(toDraw);
      }

      public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
        return EditorGUIUtility.singleLineHeight;
      }

      private static void initStyle() {
        if (_abbreviationStyle == null) {
          _abbreviationStyle = new GUIStyle(EditorStyles.label);
          _abbreviationStyle.alignment = TextAnchor.MiddleRight;
          _abbreviationStyle.padding = new RectOffset(0, 5, 0, 0);

          Color textColor = _abbreviationStyle.normal.textColor;
          textColor.a = 0.5f;
          _abbreviationStyle.normal.textColor = textColor;
        }
      }
    }
#endif
  }
}

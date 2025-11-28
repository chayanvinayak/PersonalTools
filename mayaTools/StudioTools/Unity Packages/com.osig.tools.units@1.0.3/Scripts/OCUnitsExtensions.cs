using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.Units {

  public static class OCUnitsExtensions {

    private static Dictionary<int, GUIContent> GUIContents = new Dictionary<int, GUIContent>();

    /// <summary>
    /// Given a raw value measures in pixels, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsPixels(this int pixels) {
      return new OCValue(pixels, OCUnits.Pixels);
    }

    /// <summary>
    /// Given a raw value measures in pixels, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsPixels(this float pixels) {
      return new OCValue(pixels, OCUnits.Pixels);
    }

    /// <summary>
    /// Given a raw value measures in meters, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsMeters(this int meters) {
      return new OCValue(meters, OCUnits.Meters);
    }

    /// <summary>
    /// Given a raw value measures in meters, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsMeters(this float meters) {
      return new OCValue(meters, OCUnits.Meters);
    }

    /// <summary>
    /// Given a raw value measures in degrees, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsDegrees(this int degrees) {
      return new OCValue(degrees, OCUnits.Degrees);
    }

    /// <summary>
    /// Given a raw value measures in degrees, create an OCValue that has the same
    /// magnitude and units.
    /// </summary>
    public static OCValue AsDegrees(this float degrees) {
      return new OCValue(degrees, OCUnits.Degrees);
    }

    public static string Abbreviation(this OCUnits type) {
      switch (type) {
        case OCUnits.Pixels:
          return "px";
        case OCUnits.Meters:
          return "m";
        case OCUnits.Degrees:
          return "deg";
        default:
          throw new ArgumentException($"Invalid OCUnits type: {type}");
      }
    }

    public static string FullName(this OCUnits type) {
      switch (type) {
        case OCUnits.Pixels:
          return "Pixels";
        case OCUnits.Meters:
          return "Meters";
        case OCUnits.Degrees:
          return "Degrees";
        default:
          throw new ArgumentException($"Invalid OCUnits type: {type}");
      }
    }

    public static GUIContent GUIContent(this OCUnits type) {
      GUIContent content;
      if (!GUIContents.TryGetValue((int)type, out content)) {
        content = new GUIContent(Abbreviation(type), FullName(type));
        GUIContents[(int)type] = content;
      }
      return content;
    }
  }
}

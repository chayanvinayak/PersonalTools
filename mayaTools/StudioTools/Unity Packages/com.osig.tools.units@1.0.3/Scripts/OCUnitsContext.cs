using UnityEngine;
using UnityEngine.Profiling;
using System.Collections.Generic;

namespace OSIG.Tools.Units {

  /// <summary>
  /// The OCUnitsContext is an object that be used to convert an OCValue to world-space
  /// meters.  You can acquire an OCUnitsContext by using the constructor and passing in 
  /// the gameObject you want to do conversions for.  An OCUnitsContext is only valid for
  /// OCValues fields stored on that specific target GameObject.
  /// </summary>
  public class OCUnitsContext : IOCUnitsContext {

    /// <summary>
    /// Stores direct conversion ratio from the keyed units to meters.  So for example, if there
    /// are 500 pixels pier meter, the value stored in this table would be 1/500.
    /// </summary>
    public Dictionary<OCUnits, float> UnitConversions = new Dictionary<OCUnits, float>();

    private bool _isDirty = false;
    public bool IsDirty => _isDirty;

    public static void GetCascadedProperties(GameObject gameObject, out OCPixelsToMetersConversion pixelConversion,
                                                                    out float pixelsPerMeter,
                                                                    out float pixelsPerDegree,
                                                                    out float viewDistance) {
      Profiler.BeginSample("DynamicUnits.GetCascadedProperties");
      try {
        OCPixelsToMetersConversion? pixelConversionNullable = null;
        float? pixelsPerMeterNullable = null;
        float? pixelsPerDegreeNullable = null;
        float? viewDistanceNullable = null;

        Transform currTransform = gameObject.transform;
        do {
          if (currTransform.TryGetComponent<OCUnitsSettings>(out var settings) && settings.enabled) {
            if (!pixelConversionNullable.HasValue && settings.PixelConversion.HasValue) {
              pixelConversionNullable = settings.PixelConversion;
            }

            if (!pixelsPerMeterNullable.HasValue && settings.PixelsPerMeter.HasValue) {
              pixelsPerMeterNullable = settings.PixelsPerMeter;
            }

            if (!pixelsPerDegreeNullable.HasValue && settings.PixelsPerDegree.HasValue) {
              pixelsPerDegreeNullable = settings.PixelsPerDegree;
            }

            if (!viewDistanceNullable.HasValue && settings.ViewDistance.HasValue) {
              viewDistanceNullable = settings.ViewDistance;
            }
          }

          currTransform = currTransform.parent;
        } while (currTransform != null);

        pixelConversion = pixelConversionNullable.HasValue ? pixelConversionNullable.Value : OCUnitsDefaults.PixelConversionMode;
        pixelsPerMeter = pixelsPerMeterNullable.HasValue ? pixelsPerMeterNullable.Value : OCUnitsDefaults.PixelsPerMeter;
        pixelsPerDegree = pixelsPerDegreeNullable.HasValue ? pixelsPerDegreeNullable.Value : OCUnitsDefaults.PixelsPerDegree;
        viewDistance = viewDistanceNullable.HasValue ? viewDistanceNullable.Value : OCUnitsDefaults.ViewDistance;
      } finally {
        Profiler.EndSample();
      }
    }

    public OCUnitsContext() {
      UnitConversions[OCUnits.Degrees] = 1;
      UnitConversions[OCUnits.Pixels] = 1;
      UnitConversions[OCUnits.Meters] = 1;
      Dirty();
    }

    public OCUnitsContext(GameObject target) {
      Dirty();
      UpdateIfDirty(target);
    }

    public void Dirty() {
      _isDirty = true;
    }

    public void UpdateIfDirty(GameObject target) {
      if (!_isDirty) {
        return;
      }
      _isDirty = false;

      GetCascadedProperties(target,
                        out OCPixelsToMetersConversion pixelConversion,
                        out float pixelsPerMeter,
                        out float pixelsPerDegree,
                        out float viewDistance);

      UnitConversions[OCUnits.Meters] = 1;

      switch (pixelConversion) {
        case OCPixelsToMetersConversion.PixelsToMeters:
          UnitConversions[OCUnits.Pixels] = 1 / pixelsPerMeter;
          break;
        case OCPixelsToMetersConversion.PixelsPerDegree:
          UnitConversions[OCUnits.Pixels] = viewDistance * Mathf.Deg2Rad / pixelsPerDegree;
          break;
        default:
          Debug.LogWarning($"Currently unsupported pixel conversion type: [{pixelConversion}]");
          UnitConversions[OCUnits.Pixels] = 1.0f;
          break;
      }

      UnitConversions[OCUnits.Degrees] = viewDistance * Mathf.Deg2Rad;
    }

    public OCValue Convert(float meters, OCUnits toUnits) {
      return new OCValue(meters / UnitConversions[toUnits], toUnits);
    }

    public float GetConversionRatio(OCUnits units) {
      return UnitConversions[units];
    }

    /// <summary>
    /// OCUnitsContext.Native is a struct-only version of the OCUnitsContext class that is 
    /// safe to be used inside of the Unity Job System.  It does not provide Dictionary-style
    /// access, but you can still call GetConversionRatio and use it in OCValue related methods.
    /// </summary>
    public struct Native : IOCUnitsContext {
      private float _pixelsToMeters;
      private float _degreesToMeters;
      private bool _upToDate; //invert instead of isDirty so that default struct is in a dirty state

      public bool IsDirty => !_upToDate;

      public Native(GameObject target) {
        _pixelsToMeters = default;
        _degreesToMeters = default;
        _upToDate = false;

        UpdateIfDirty(target);
      }

      public Native(float pixelsToMeters, float degreesToMeters) {
        _pixelsToMeters = pixelsToMeters;
        _degreesToMeters = degreesToMeters;
        _upToDate = true;
      }

      public void Dirty() {
        _upToDate = false;
      }

      public void UpdateIfDirty(GameObject target) {
        if (_upToDate) {
          return;
        }
        _upToDate = true;

        GetCascadedProperties(target,
                          out OCPixelsToMetersConversion pixelConversion,
                          out float pixelsPerMeter,
                          out float pixelsPerDegree,
                          out float viewDistance);

        switch (pixelConversion) {
          case OCPixelsToMetersConversion.PixelsToMeters:
            _pixelsToMeters = 1 / pixelsPerMeter;
            break;
          case OCPixelsToMetersConversion.PixelsPerDegree:
            _pixelsToMeters = viewDistance * Mathf.Deg2Rad / pixelsPerDegree;
            break;
          default:
            Debug.LogWarning($"Currently unsupported pixel conversion type: [{pixelConversion}]");
            _pixelsToMeters = 1.0f;
            break;
        }

        _degreesToMeters = viewDistance * Mathf.Deg2Rad;
      }

      public float GetConversionRatio(OCUnits units) {
        switch (units) {
          case OCUnits.Pixels:
            return _pixelsToMeters;
          case OCUnits.Degrees:
            return _degreesToMeters;
          default:
            return 1;
        }
      }

      public static implicit operator Native(OCUnitsContext ctx) {
        return new Native(ctx.UnitConversions[OCUnits.Pixels], ctx.UnitConversions[OCUnits.Degrees]);
      }
    }
  }
}

using UnityEngine;
using System.Collections.Generic;
#if UNITY_EDITOR
using OSIG.Tools.Utility;
using UnityEditor;
#endif

namespace OSIG.Tools.Units {

  /// <summary>
  /// This component can be used to change the default unit conversion settings for all sibling components.
  /// OCUnitsSettings overrides will cascade downwards in the hierarchy until they are overridden by another
  /// OCUnitsSettings component.
  /// </summary>
  [ExecuteAlways]
  public class OCUnitsSettings : MonoBehaviour {

    public const string PixelConversionName = nameof(_pixelConversion);
    public const string PixelsPerMeterName = nameof(_pixelsPerMeter);
    public const string PixelsPerDegreeName = nameof(_pixelsPerDegree);
    public const string ViewDistanceName = nameof(_viewDistance);

    [SerializeField]
    private OCPixelsToMetersConversion _pixelConversion = OCUnitsDefaults.PixelConversionMode;
    [SerializeField]
    private bool _pixelConversionOverride = false;
    public virtual OCPixelsToMetersConversion? PixelConversion {
      get {
        return _pixelConversionOverride ? _pixelConversion : (OCPixelsToMetersConversion?)null;
      }
      set {
        _pixelConversionOverride = value.HasValue;
        _pixelConversion = value.GetValueOrDefault();
        dirtyChildren();
      }
    }

    [SerializeField]
    private float _pixelsPerMeter = OCUnitsDefaults.PixelsPerMeter;
    [SerializeField]
    private bool _pixelsPerMeterOverride = false;
    public virtual float? PixelsPerMeter {
      get {
        return _pixelsPerMeterOverride ? _pixelsPerMeter : (float?)null;
      }
      set {
        _pixelsPerMeterOverride = value.HasValue;
        _pixelsPerMeter = value.GetValueOrDefault();
        dirtyChildren();
      }
    }

    [SerializeField]
    private float _pixelsPerDegree = OCUnitsDefaults.PixelsPerDegree;
    [SerializeField]
    private bool _pixelsPerDegreeOverride = false;
    public virtual float? PixelsPerDegree {
      get {
        return _pixelsPerDegreeOverride ? _pixelsPerDegree : (float?)null;
      }
      set {
        _pixelsPerDegreeOverride = value.HasValue;
        _pixelsPerDegree = value.GetValueOrDefault();
        dirtyChildren();
      }
    }

    [SerializeField]
    private float _viewDistance = OCUnitsDefaults.ViewDistance;
    [SerializeField]
    private bool _viewDistanceOverride = false;
    public virtual float? ViewDistance {
      get {
        return _viewDistanceOverride ? _viewDistance : (float?)null;
      }
      set {
        _viewDistanceOverride = value.HasValue;
        _viewDistance = value.GetValueOrDefault();
        dirtyChildren();
      }
    }

    protected virtual void OnValidate() {
      _pixelsPerMeter = _pixelsPerMeter >= 0.0f ? _pixelsPerMeter : 0.0f;
      _pixelsPerDegree = _pixelsPerDegree >= 0.0f ? _pixelsPerDegree : 0.0f;
      _viewDistance = _viewDistance >= 0.0f ? _viewDistance : 0.0f;
      dirtyChildren();
    }

    protected virtual void OnEnable() {
      dirtyChildren();
    }

    protected virtual void OnDisable() {
      dirtyChildren();
    }

    private static List<IOCUnitsContextCache> _tmpList = new List<IOCUnitsContextCache>();
    private void dirtyChildren() {
      GetComponentsInChildren(_tmpList);
      foreach (var component in _tmpList) {
        component.OnUnitsContextDirtied();
      }
    }

#if UNITY_EDITOR
    [CanEditMultipleObjects]
    [CustomEditor(typeof(OCUnitsSettings))]
    public class Editor : EditorBase {

      protected override void OnEnable() {
        base.OnEnable();

        Decorate(nameof(_pixelConversion), p => {
          if (GUILayout.Button("Open Unit Conversion Window")) {
            OCUnitsConversionHelper.ShowHelper();
          }
        });

        Decorate(nameof(_pixelConversion), p => header("Pixel Settings"));
        DrawOverride(nameof(_pixelConversion));
        DrawOverride(nameof(_pixelsPerMeter));
        DrawOverride(nameof(_pixelsPerDegree));

        Decorate(nameof(_viewDistance), p => header("Degree Settings"));
        DrawOverride(nameof(_viewDistance));
      }

      private void header(string label) {
        EditorGUILayout.Space();
        EditorGUILayout.LabelField(label, EditorStyles.boldLabel);
      }

      private void DrawOverride(string value) {
        Draw(value, value + "Override", (valueProp, toggleProp) => {
          EditorGUILayout.BeginHorizontal();
          if (toggleProp.hasMultipleDifferentValues) {
            EditorGUI.BeginDisabledGroup(true);
            EditorGUI.showMixedValue = true;
            EditorGUILayout.PropertyField(valueProp);
            EditorGUI.showMixedValue = false;
            EditorGUI.EndDisabledGroup();
          } else {
            EditorGUI.BeginDisabledGroup(!toggleProp.boolValue);
            EditorGUILayout.PropertyField(valueProp);
            EditorGUI.EndDisabledGroup();
          }

          EditorGUILayout.PropertyField(toggleProp, GUIContent.none, GUILayout.Width(20));
          EditorGUILayout.EndHorizontal();
        });
      }
    }
#endif
  }
}

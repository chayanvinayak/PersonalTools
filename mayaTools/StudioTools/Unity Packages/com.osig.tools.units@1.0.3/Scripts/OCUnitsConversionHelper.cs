#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;
using System.Linq;

namespace OSIG.Tools.Units {

  public class OCUnitsConversionHelper : EditorWindow {

    [SerializeField]
    [Tooltip("All selected objects will be converted to use this unit type.")]
    private OCUnits _destinationUnits = OCUnits.Meters;

    [SerializeField]
    [Tooltip("If checked, all children of selected objects will also be converted.")]
    private bool _convertChildObjects = true;

    [SerializeField]
    [Tooltip("Apply this scale to all OCValues.")]
    private float _scaleToApply = 1.0f;

    private GUIContent _convertObjectsButtonContent;
    private GUIContent _changeUnitsButtonContent;

    [MenuItem("OCUI/Unit Conversion Helper")]
    public static void ShowHelper() {
      GetWindow<OCUnitsConversionHelper>("OCUnits Conversion").ShowUtility();
    }

    void Awake() {
      _convertObjectsButtonContent = new GUIContent("Convert Objects", "Unit type will change, and value will be adjusted so that the content keeps its world size given the above parameters.");
      _changeUnitsButtonContent = new GUIContent("Change Units Only", "Unit type will change, and the value will stay the same.  The world size will very likely change as a result!");
    }

    void OnGUI() {
      var sobj = new SerializedObject(this);
      EditorGUILayout.PropertyField(sobj.FindProperty(nameof(_destinationUnits)));
      EditorGUILayout.PropertyField(sobj.FindProperty(nameof(_convertChildObjects)));
      EditorGUILayout.PropertyField(sobj.FindProperty(nameof(_scaleToApply)));
      sobj.ApplyModifiedProperties();
      sobj.Dispose();

      using (new GUILayout.HorizontalScope()) {
        if (GUILayout.Button(_convertObjectsButtonContent)) {
          changeUnits(scale: true);
        }
        if (GUILayout.Button(_changeUnitsButtonContent)) {
          changeUnits(scale: false);
        }
      }
    }

    private MonoBehaviour[] behaviours {
      get {
        if (_convertChildObjects) {
          return Selection.gameObjects.SelectMany(go => go.GetComponentsInChildren<MonoBehaviour>()).
                                       Distinct().
                                       ToArray();
        } else {
          return Selection.gameObjects.SelectMany(go => go.GetComponents<MonoBehaviour>()).
                                       ToArray();
        }
      }
    }

    private void changeUnits(bool scale) {
      foreach (var behaviour in behaviours) {
        var sobj = new SerializedObject(behaviour as Object);

        var it = sobj.GetIterator();
        while (it.NextVisible(enterChildren: true)) {
          if (it.type == nameof(OCValue)) {
            ConvertProperty(it, _destinationUnits, scale, _scaleToApply);
          }
        }

        sobj.Dispose();
      }
    }

    public static void ConvertProperty(SerializedProperty property, OCUnits dstUnits, bool scale = true, float scaleToApply = 1.0f) {
      foreach (var obj in property.serializedObject.targetObjects) {
        OCUnitsContext ctx = null;

        if (obj is Component component) {
          ctx = new OCUnitsContext(component.gameObject);
        }

        var sObj = new SerializedObject(obj);
        var singleProp = sObj.FindProperty(property.propertyPath);

        var valueProp = singleProp.FindPropertyRelative(OCValue.ValuePropertyName);
        var unitsProp = singleProp.FindPropertyRelative(OCValue.UnitsPropertyName);

        if (scale && ctx != null) {
          valueProp.floatValue *= ctx.UnitConversions[(OCUnits)unitsProp.intValue];
          valueProp.floatValue /= ctx.UnitConversions[dstUnits];
        }

        valueProp.floatValue *= scaleToApply;

        unitsProp.intValue = (int)dstUnits;

        sObj.ApplyModifiedProperties();
        sObj.Dispose();
      }

      property.serializedObject.Update();
    }
  }
}
#endif

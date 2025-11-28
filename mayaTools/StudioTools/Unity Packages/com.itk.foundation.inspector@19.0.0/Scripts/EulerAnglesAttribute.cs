using UnityEngine;
using UnityEditor;

#if UNITY_EDITOR
namespace ITK
{
    /// <summary>
    /// By adding the [EulerAngles] attribute to a property, you get an editor that lets you get/set euler angles, sort of like Transform's rotation.
    /// </summary>
    /// <remarks>Based on https://answers.unity.com/questions/1314080/use-euler-angles-for-quaternion-variable-in-the-in.html</remarks>
    [CustomPropertyDrawer(typeof(EulerAnglesAttribute))]
    public class EulerAnglesDrawer : PropertyDrawer
    {
        public override float GetPropertyHeight(SerializedProperty property, GUIContent label)
        {
            return EditorGUIUtility.singleLineHeight * (EditorGUIUtility.wideMode ? 1f : 2f);
        }

        public override void OnGUI(Rect position, SerializedProperty property, GUIContent label)
        {
            Vector3 euler = property.quaternionValue.eulerAngles;
            var propLabel = EditorGUI.BeginProperty(position, label, property);
            EditorGUI.BeginChangeCheck();
            euler = EditorGUI.Vector3Field(position, propLabel, euler);
            if (EditorGUI.EndChangeCheck())
                property.quaternionValue = Quaternion.Euler(euler);
            EditorGUI.EndProperty();
        }
    }
}
#endif

namespace ITK
{
    public class EulerAnglesAttribute : PropertyAttribute { }
}


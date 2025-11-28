using UnityEngine;
using UnityEditor;

#if UNITY_EDITOR
namespace ITK
{
    // Based on https://gist.github.com/hitarthdoc/b622f3b4d85f160f9e3e5101489c1e6d
    [CustomPropertyDrawer(typeof(MinMaxAttribute))]
    public class MinMaxDrawer : PropertyDrawer
    {
        public override void OnGUI(Rect position, SerializedProperty property, GUIContent label)
        {
            MinMaxAttribute minMax = attribute as MinMaxAttribute;
            var foldoutPos = position;
            foldoutPos.width = EditorGUIUtility.labelWidth;
            foldoutPos.height = EditorGUIUtility.singleLineHeight;
            property.isExpanded = EditorGUI.Foldout(foldoutPos, property.isExpanded, label, true);

            if (property.propertyType == SerializedPropertyType.Vector2)
            {
                var (minValue, maxValue) = (property.vector2Value.x, property.vector2Value.y);
                var (minLimit, maxLimit) = (minMax.MinLimit, minMax.MaxLimit);
                position.height = EditorGUIUtility.singleLineHeight;
                EditorGUI.MinMaxSlider(position, label, ref minValue, ref maxValue, minLimit, maxLimit);
                property.vector2Value = new Vector2(minValue, maxValue);

                if (property.isExpanded)
                {
                    EditorGUI.indentLevel++;
                    position.y += EditorGUIUtility.singleLineHeight;
                    EditorGUI.BeginProperty(position, label, property);
                    property.vector2Value = EditorGUI.Vector2Field(position, "Min/Max", property.vector2Value);
                    EditorGUI.EndProperty();
                    EditorGUI.indentLevel--;
                }
            }
            else if (property.propertyType == SerializedPropertyType.Vector2Int)
            {
                (float minValue, float maxValue) = (property.vector2IntValue.x, property.vector2IntValue.y);
                var (minLimit, maxLimit) = (Mathf.RoundToInt(minMax.MinLimit), Mathf.RoundToInt(minMax.MaxLimit));
                position.height = EditorGUIUtility.singleLineHeight;
                EditorGUI.MinMaxSlider(position, label, ref minValue, ref maxValue, minLimit, maxLimit);
                property.vector2IntValue = new Vector2Int(Mathf.RoundToInt(minValue), Mathf.RoundToInt(maxValue));

                if (property.isExpanded)
                {
                    EditorGUI.indentLevel++;
                    position.y += EditorGUIUtility.singleLineHeight;
                    EditorGUI.BeginProperty(position, label, property);
                    property.vector2IntValue = EditorGUI.Vector2IntField(position, "Min/Max", property.vector2IntValue);
                    EditorGUI.EndProperty();
                    EditorGUI.indentLevel--;
                }
            }
        }

        // this method lets unity know how big to draw the property. We need to override this because it could end up meing more than one line big
        public override float GetPropertyHeight(SerializedProperty property, GUIContent label) => EditorGUIUtility.singleLineHeight * (property.isExpanded ? 2 : 1);
    }
}
#endif

namespace ITK
{
    public class MinMaxAttribute : PropertyAttribute
    {
        public float MinLimit = 0;
        public float MaxLimit = 1;

        public MinMaxAttribute(int min, int max)
        {
            MinLimit = min;
            MaxLimit = max;
        }
    }
}

using System;
using UnityEngine;
using UnityEditor;

#if UNITY_EDITOR
namespace ITK
{
    [CustomPropertyDrawer(typeof(FilterParameters))]
    public class FilterParametersEditor : PropertyDrawer
    {
        public override float GetPropertyHeight(SerializedProperty prop,
                                             GUIContent label)
        {
            var filterTypeProp = prop.FindPropertyRelative("FilterType");
            FilterType filterType = (FilterType)filterTypeProp.enumValueIndex;
            return base.GetPropertyHeight(filterTypeProp, label) +
                (
                filterType == FilterType.SingleExponential ? EditorGUI.GetPropertyHeight(prop.FindPropertyRelative("SingleExponentialParameters"), label) :
                filterType == FilterType.SimpleDoubleExponential ? EditorGUI.GetPropertyHeight(prop.FindPropertyRelative("SimpleDoubleExponentialParameters"), label) :
                filterType == FilterType.DoubleExponential ? EditorGUI.GetPropertyHeight(prop.FindPropertyRelative("DoubleExponentialParameters"), label) :
                filterType == FilterType.OneEuro ? EditorGUI.GetPropertyHeight(prop.FindPropertyRelative("OneEuroParameters"), label) :
                filterType == FilterType.OneRupee ? EditorGUI.GetPropertyHeight(prop.FindPropertyRelative("OneRupeeParameters"), label) : 0f
                );
        }
        public override void OnGUI(Rect position, SerializedProperty prop, GUIContent label)
        {
            var label2 = EditorGUI.BeginProperty(position, label, prop);

            var filterTypeProp = prop.FindPropertyRelative("FilterType");
            FilterType filterType = (FilterType)filterTypeProp.enumValueIndex;
            var typeHeight = EditorGUI.GetPropertyHeight(filterTypeProp, label2);
            Rect typeRect = new Rect(position.x, position.y, position.width, typeHeight);
            Rect detailRect = new Rect(position.x + 20, position.y + typeHeight, position.width - 20, position.height - typeHeight);
            EditorGUI.PropertyField(typeRect, filterTypeProp, label2);

            switch (filterType)
            {
                case FilterType.SingleExponential:
                    EditorGUI.PropertyField(detailRect, prop.FindPropertyRelative("SingleExponentialParameters"), true);
                    break;
                case FilterType.SimpleDoubleExponential:
                    EditorGUI.PropertyField(detailRect, prop.FindPropertyRelative("SimpleDoubleExponentialParameters"), true);
                    break;
                case FilterType.DoubleExponential:
                    EditorGUI.PropertyField(detailRect, prop.FindPropertyRelative("DoubleExponentialParameters"), true);
                    break;
                case FilterType.OneEuro:
                    EditorGUI.PropertyField(detailRect, prop.FindPropertyRelative("OneEuroParameters"), true);
                    break;
                case FilterType.OneRupee:
                    EditorGUI.PropertyField(detailRect, prop.FindPropertyRelative("OneRupeeParameters"), true);
                    break;
            }

            EditorGUI.EndProperty();
        }
    }
}
#endif

namespace ITK
{
    public interface IFilterParameters { }

    public enum FilterType
    {
        Identity,
        SingleExponential,
        SimpleDoubleExponential,
        DoubleExponential,
        OneEuro,
        OneRupee,
    }

    [Serializable]
    public class FilterParameters
    {
        public FilterType FilterType = FilterType.Identity;

        [ExtendedScriptableObject]
        public SingleExponentialParameters SingleExponentialParameters = null;

        [ExtendedScriptableObject]
        public SimpleDoubleExponentialParameters SimpleDoubleExponentialParameters = null;

        [ExtendedScriptableObject]
        public DoubleExponentialParameters DoubleExponentialParameters = null;

        [ExtendedScriptableObject]
        public OneEuroParameters OneEuroParameters = null;

        [ExtendedScriptableObject]
        public OneRupeeParameters OneRupeeParameters = null;

        public Filter<T> CreateFilter<T>()
        {
            IFilterParameters parameters = null;
            switch (FilterType)
            {
                case FilterType.SingleExponential:
                    parameters = SingleExponentialParameters;
                    break;
                case FilterType.SimpleDoubleExponential:
                    parameters = SimpleDoubleExponentialParameters;
                    break;
                case FilterType.DoubleExponential:
                    parameters = DoubleExponentialParameters;
                    break;
                case FilterType.OneEuro:
                    parameters = OneEuroParameters;
                    break;
                case FilterType.OneRupee:
                    parameters = OneRupeeParameters;
                    break;
            }
            return CreateFilter<T>(parameters);
        }

        public static Filter<T> CreateFilter<T>(IFilterParameters parameters)
        {
            switch (parameters)
            {
                case SimpleDoubleExponentialParameters p:
                    return Filters.DoubleExponential<T>(p);
                case SingleExponentialParameters p:
                    return Filters.SingleExponential<T>(p);
                case DoubleExponentialParameters p:
                    return Filters.DoubleExponential<T>(p);
                case OneRupeeParameters p:
                    return Filters.OneRupee<T>(p);
                case OneEuroParameters p:
                    return Filters.OneEuro<T>(p);
                default:
                    return Filters.Identity<T>();
            }
        }
    }
}

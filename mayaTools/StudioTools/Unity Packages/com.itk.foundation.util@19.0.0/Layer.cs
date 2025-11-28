using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    using System;
    using UnityEditor;
    using UnityEngine;

    // Based on: https://forum.unity.com/threads/get-the-layernumber-from-a-layermask.114553/#post-3463787
    [Serializable]
    public struct Layer
    {
#if UNITY_EDITOR
        [CustomPropertyDrawer(typeof(Layer))]
        public class LayerDrawer : PropertyDrawer
        {
            public override void OnGUI(Rect position, SerializedProperty property, GUIContent label)
            {
                SerializedProperty layerProp = property.FindPropertyRelative("Index");
                layerProp.intValue = EditorGUI.LayerField(position, label, layerProp.intValue);
            }
        }
#endif
        [SerializeField]
        public int Index;

        public int Mask { get { return 1 << Index; } }

        public string Name
        {
            get { return LayerMask.LayerToName(Index); }
            set { Index = LayerMask.NameToLayer(value); }
        }

        public static implicit operator int(Layer l)
        {
            return l.Index;
        }

        public static implicit operator Layer(int i)
        {
            return new Layer() { Index = i };
        }

        public Layer(int index)
        {
            Index = index;
        }

        public Layer(string name)
        {
            Index = LayerMask.NameToLayer(name);
        }
    }
}
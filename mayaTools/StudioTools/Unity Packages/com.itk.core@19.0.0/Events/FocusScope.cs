using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Core/FocusScope")]
    [InspectorHelp("A scope for maintaining a focused element within.",
                   "Each focus scope can maintain a single focused element, and there can be one active scope at a time.")]
    public class FocusScope : MonoBehaviour
    {
        public Element FocusElement { get; internal set; }

#if UNITY_EDITOR
        [CustomEditor(typeof(FocusScope))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FocusScope> { }

#endif
    }
}

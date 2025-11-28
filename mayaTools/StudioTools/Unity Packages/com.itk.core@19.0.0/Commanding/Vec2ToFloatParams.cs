using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "Vec2ToFloat", menuName = "ITK/Commanding/ArgAdapter/Vec2ToFloat")]
    public class Vec2ToFloatParams : ScriptableObject
    {
        public enum Component { X, Y };
        public Component ComponentToUse = Component.X;
    }
}

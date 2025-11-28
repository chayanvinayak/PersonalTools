using UnityEngine;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("Represents a Command with Vec2 data, which can be raised by a command producer (devices, ui), and listened for by CommandHandlers")]
    [CreateAssetMenu(fileName = "Vec2Command", menuName = "ITK/Commanding/Vec2Command")]
    public class Vec2Command : ITKCommand
    {
#if UNITY_EDITOR
        [CustomEditor(typeof(Vec2Command))]
        [CanEditMultipleObjects]
        public class Vec2CommandEditor : ITKCommandEditor { }
#endif
    }

    public class Vec2CommandArgs : CommandArgs
    {
        public override void Accept(ICommandArgVisitor v)
        {
            v.Visit(this);
        }

        public Vector2 Data;
    }
}

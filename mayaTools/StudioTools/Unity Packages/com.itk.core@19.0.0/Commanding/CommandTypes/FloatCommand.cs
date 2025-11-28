using UnityEngine;
using UnityEditor;
namespace ITK
{
    [InspectorHelp("Represents a Command with float data, which can be raised by a command producer (devices, ui), and listened for by CommandHandlers")]
    [CreateAssetMenu(fileName = "FloatCommand", menuName = "ITK/Commanding/FloatCommand")]
    public class FloatCommand : ITKCommand
    {
#if UNITY_EDITOR
        [CustomEditor(typeof(FloatCommand))]
        [CanEditMultipleObjects]
        public class FloatCommandEditor : ITKCommandEditor { }
#endif
    }

    public class FloatCommandArgs : CommandArgs
    {
        public override void Accept(ICommandArgVisitor v)
        {
            v.Visit(this);
        }

        public float Data;
    }
}

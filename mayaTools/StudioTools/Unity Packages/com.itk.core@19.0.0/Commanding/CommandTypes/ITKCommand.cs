using UnityEngine;

namespace ITK
{
    [InspectorHelp("Represents a stateless Command, which can be raised by a command producer (devices, ui), and listened for by CommandHandlers")]
    [CreateAssetMenu(fileName = "Command", menuName = "ITK/Commanding/Command")]
    public class ITKCommand : ScriptableObject
    {
    }


    public enum CommandLifetimePhase { Unknown, Begin, Update, End, Cancel, Instant };
    public class CommandArgs
    {
        public ITKCommand Command;
        public CommandLifetimePhase Phase;
        public bool InputCaptured = true;

        public void CopyFrom(CommandArgs from)
        {
            Command = from.Command;
            Phase = from.Phase;
            InputCaptured = from.InputCaptured;
        }

        public virtual void Accept(ICommandArgVisitor v)
        {
            v.Visit(this);
        }
    }

    public interface ICommandHandler : ICommandValidator
    {
        void OnCommand(CommandArgs args);
    }

    public interface ICommandValidator
    {
        bool CanHandleCommand(ITKCommand command);
    }

    public interface ICommandArgVisitor
    {
        public void Visit(CommandArgs a);
        public void Visit(FloatCommandArgs a);
        public void Visit(Vec2CommandArgs a);
    }
}

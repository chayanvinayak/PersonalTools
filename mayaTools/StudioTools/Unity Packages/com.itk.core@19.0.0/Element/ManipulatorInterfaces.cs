
namespace ITK
{
    [InspectorHelp("An interface for handing events related manipulator buttons and movement.",
                   "Implementing classes can respond to events about button press changes and manipulator movement. For pokes, 'down' means contacting the hit volume.")]
    public interface IManipulatorEventHandler
    {
        void OnManipulatorDown(ManipulationEventArgs eventArgs);
        void OnManipulatorMove(ManipulationEventArgs eventArgs);
        void OnManipulatorUp(ManipulationEventArgs eventArgs);
    }
}

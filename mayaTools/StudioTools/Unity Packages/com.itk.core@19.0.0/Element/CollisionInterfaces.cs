
namespace ITK
{
    [InspectorHelp("An event interface for when any manipulator enters/exits an elements Proximity volume.",
                   "These events apply specificly to the Element that is the Target - it is not inclusive of children.\n\n" +
                   "Note that you will get this for each colliding manipulator. If you want to know 'are any manipulators in proximity', IProximityChangedHandler is a better option.\n\n" +
                   "Elements without a Proximity collider will not see these events.\n" +
                   "The order of collision events is deterministic - Promimity Enter, Hover Enter, Hit Enter, Hit Exit, Hover Exit, Proximity Exit.")]
    public interface IProximityHandler
    {
        void OnProximityEnter(ManipulationEventArgs eventArgs);
        void OnProximityExit(ManipulationEventArgs eventArgs);
    }

    [InspectorHelp("An event interface for when any manipulator enters/exits an elements Hover volume.",
                   "These events apply specificly to the Element that is the Target - it is not inclusive of children.\n\n" +
                   "Note that you will get this for each colliding manipulator. If you want to know 'are any manipulators in hover', IHoverChangedHandler is a better option.\n\n" +
                   "Elements without a Hover collider will not see these events.\n" +
                   "The order of collision events is deterministic - Promimity Enter, Hover Enter, Hit Enter, Hit Exit, Hover Exit, Proximity Exit.")]
    public interface IHoverHandler
    {
        void OnHoverEnter(ManipulationEventArgs eventArgs);
        void OnHoverExit(ManipulationEventArgs eventArgs);
    }

    [InspectorHelp("An event interface for when any manipulator enters/exits an elements Hit volume.",
                   "These events apply specificly to the Element that is the Target - it is not inclusive of children.\n\n" +
                   "Note that you will get this for each colliding manipulator. If you want to know 'are any manipulators in hit', IHitChangedHandler is a better option.\n\n" +
                   "Elements without a Hit collider will not see these events.\n" +
                   "The order of collision events is deterministic - Promimity Enter, Hover Enter, Hit Enter, Hit Exit, Hover Exit, Proximity Exit.")]
    public interface IHitHandler
    {
        void OnHitEnter(ManipulationEventArgs eventArgs);
        void OnHitExit(ManipulationEventArgs eventArgs);
    }

    [InspectorHelp("An event interface for when gaze enters/exits an elements Hit volume.",
                   "While gaze is technically a manipulator, it's handled specially such that you still get Gaze events when the gaze manipuator is TargetOnly.\n\n" +
                   "These events apply specificly to the Element that is the Target - it is not inclusive of children.\n\n" +
                   "Elements without a Hit collider will not see these events.")]
    public interface IGazeHandler
    {
        void OnGazeEnter(ManipulationEventArgs eventArgs);
        void OnGazeExit(ManipulationEventArgs eventArgs);
    }
}

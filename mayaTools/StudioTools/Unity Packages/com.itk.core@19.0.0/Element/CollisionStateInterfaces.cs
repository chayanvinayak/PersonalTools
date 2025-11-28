namespace ITK
{
    [InspectorHelp("An event interface for when manipulators enter/exit an elements proximity volume.",
               "Implementing classes want to know 'are any manipulators in proximity?'. Where proximity typically means the near vicinity of an element.")]
    public interface IProximityChangedHandler
    {
        void OnProximityChanged(ITKChangedEventArgs<bool> eventArgs);
    }

    [InspectorHelp("An event interface for when manipulators enter/exit an elements hover volume.",
               "Implementing classes want to know 'are any manipulators in hover?'. Where hover typically means directly in front of (but not hitting) an element.")]
    public interface IHoverChangedHandler
    {
        void OnHoverChanged(ITKChangedEventArgs<bool> eventArgs);
    }

    [InspectorHelp("An event interface for when manipulators enter/exit an elements hit volume.",
               "Implementing classes want to know 'are any manipulators hitting this element?'. Where hit means a manipulator is touching an element (actually similar to hover in 2d UI).")]
    public interface IHitChangedHandler
    {
        void OnHitChanged(ITKChangedEventArgs<bool> eventArgs);
    }

    [InspectorHelp("An event interface for when gaze enter/exit an elements hit volume.",
               "Implementing classes want to know 'is this element being directly looked at?'.")]
    public interface IGazeChangedHandler
    {
        void OnGazeChanged(ITKChangedEventArgs<bool> eventArgs);
    }
}

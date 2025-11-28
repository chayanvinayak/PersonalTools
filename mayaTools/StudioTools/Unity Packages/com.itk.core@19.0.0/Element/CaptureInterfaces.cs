namespace ITK
{
    [InspectorHelp("An interface for handing events related to capture changes.",
                    "Implementing classes can respond to an element getting or losing capture.\n\n" +
                    "Capturing a manipulator means that future manipulator events will be routed to this element independent of hit testing.")]
    public interface ICaptureHandler
    {
        void OnGotCapture(ManipulationEventArgs eventArgs);
        void OnLostCapture(ManipulationEventArgs eventArgs);
    }
}

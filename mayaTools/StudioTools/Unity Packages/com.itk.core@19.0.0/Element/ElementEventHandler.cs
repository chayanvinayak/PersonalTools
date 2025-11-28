
using System;

namespace ITK
{
    /// <summary>
    /// An empty implementation of a MonoBehavior for the most common event handler interfaces with no-op interface implementations.
    /// This makes it easier if you only care about a few of the events.
    /// </summary>
    [Obsolete("ElementEventHandler is being phased out. Please use implement the desired interfaces in your component.")]
    public class ElementEventHandler : DependBehavior, 
                                       IManipulatorEventHandler, 
                                       IProximityHandler,
                                       IHoverHandler,
                                       IHitHandler,
                                       IGazeHandler,
                                       IProximityChangedHandler,
                                       IHoverChangedHandler,
                                       IHitChangedHandler,
                                       IGazeChangedHandler,
                                       IFocusHandler,
                                       ICaptureHandler
    {
        public virtual void OnProximityEnter(ManipulationEventArgs eventArgs) { }
        public virtual void OnProximityExit(ManipulationEventArgs eventArgs) { }

        public virtual void OnHoverEnter(ManipulationEventArgs eventArgs) { }
        public virtual void OnHoverExit(ManipulationEventArgs eventArgs) { }

        public virtual void OnHitEnter(ManipulationEventArgs eventArgs) { }
        public virtual void OnHitExit(ManipulationEventArgs eventArgs) { }

        public virtual void OnGazeEnter(ManipulationEventArgs eventArgs) { }
        public virtual void OnGazeExit(ManipulationEventArgs eventArgs) { }

        public virtual void OnManipulatorDown(ManipulationEventArgs eventArgs) { }
        public virtual void OnManipulatorMove(ManipulationEventArgs eventArgs) { }
        public virtual void OnManipulatorUp(ManipulationEventArgs eventArgs) { }

        public virtual void OnProximityChanged(ITKChangedEventArgs<bool> eventArgs) { }
        public virtual void OnHoverChanged(ITKChangedEventArgs<bool> eventArgs) { }
        public virtual void OnHitChanged(ITKChangedEventArgs<bool> eventArgs) { }
        public virtual void OnGazeChanged(ITKChangedEventArgs<bool> eventArgs) { }

        public virtual void OnGotFocus(FocusChangedEventArgs eventArgs) { }
        public virtual void OnLostFocus(FocusLostEventArgs eventArgs) { }

        public virtual void OnGotCapture(ManipulationEventArgs eventArgs) { }
        public virtual void OnLostCapture(ManipulationEventArgs eventArgs) { }
    }

    [Obsolete("ElementAddOn is being phased out. Please use DependBehavior")]
    public class ElementAddOn : ElementEventHandler
    {
        [Depend(Flags = DependFlags.Sibling | DependFlags.Create)] public Element element;
    }
}

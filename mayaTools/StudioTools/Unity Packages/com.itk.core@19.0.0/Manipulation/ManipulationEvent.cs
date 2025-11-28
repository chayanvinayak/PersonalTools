
using System;
using UnityEngine.Events;

namespace ITK
{
    public class ManipulationEventArgs : ITKEventArgs
    {
        public ManipulationEventArgs(Element target, Manipulator manipulator, ElementCollisionDepth depth, ManipulatorButton button)
            : base(target)
        {
            Manipulator = manipulator;
            Depth = depth;
            Button = button;
            CanCapture = false;
        }

        public Manipulator Manipulator { get; protected set; }

        public ElementCollisionDepth Depth { get; protected set; }

        public ManipulatorButton Button { get; protected set; }

        public bool CanCapture { get; internal set;}
        public Element RequestedCaptureTarget { get; set; } // handlers can set this on down events to capture this manipulator

        public bool HasAction(ManipulatorAction action)
        {
            return Manipulator.HasAction(Button, action);
        }
    }

    [Serializable]
    public class ManipulationEvent : UnityEvent<ManipulationEventArgs> { }

    public class ManipulationChangedEventArgs<T> : ManipulationEventArgs
    {
        public ManipulationChangedEventArgs(Element target, T oldValue, T newValue, Manipulator manipulator, ElementCollisionDepth depth, ManipulatorButton button)
            : base(target, manipulator, depth, button)
        {
            OldValue = oldValue;
            NewValue = newValue;
        }

        public T OldValue { get; protected set; }
        public T NewValue { get; protected set; }
    }

    public class DeviceEventArgs : ITKEventArgs
    {
        public DeviceEventArgs(Element target, Device device)
              : base(target)
        {
            Device = device;
        }

        public Device Device { get; protected set; }
    }
}

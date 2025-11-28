
using System;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    public enum EventHandlePolicy
    {
        None, // not yet handled
        Continue, // was handled by something, but will continue to route to other handlers.
        StopBubbling, // components on the same GO will still receive it.
        StopPropogation, // it's handled, and no other component should handle it.
    }

    public class ITKEventArgs
    {
        public ITKEventArgs(Element target) {
            Target = target;
        }

        public Element Target { get; private set; }

        public EventHandlePolicy HandlePolicy { get; private set; } = EventHandlePolicy.None;

        public void Handle(EventHandlePolicy mode)
        {
            // it can only get more strict
            if (mode > HandlePolicy)
                HandlePolicy = mode;
        }
    }

    [System.Serializable]
    public class ITKEvent : UnityEvent<ITKEventArgs> { }

    public class ITKChangedEventArgs<T> : ITKEventArgs
    {
        public ITKChangedEventArgs(Element target, T oldValue, T newValue) : base(target)
        {
            OldValue = oldValue;
            NewValue = newValue;
        }

        public T OldValue { get; private set; }
        public T NewValue { get; private set; }
    }

    [System.Serializable]
    public class ITKChangedEvent<T> : UnityEvent<ITKChangedEventArgs<T>> { }
}

using System;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    public class TextEventArgs : DeviceEventArgs
    {
        public TextEventArgs(Element target, Device device, string text)
              : base(target, device)
        {
            Text = text;
        }

        public string Text { get; protected set; }
    }

    public interface ITextEntryHandler
    {
        void OnInsertText(TextEventArgs eventArgs);
    }

    [Flags]
    public enum KeyModifiers
    {
        None = 0,
        Shift   = 1 << 0,
        Control = 1 << 1,
        Alt     = 1 << 2,
    }

    public class KeyCodeEventArgs : DeviceEventArgs
    {
        public KeyCodeEventArgs(Element target, Device device, KeyCode keyCode, KeyModifiers modifiers)
              : base(target, device)
        {
            KeyCode = keyCode;
            Modifiers = modifiers;
        }

        public KeyCode KeyCode { get; protected set; }
        public KeyModifiers Modifiers { get; protected set; }
    }

    public interface IKeyCodeHandler
    {
        void OnKeyDown(KeyCodeEventArgs eventArgs);
        void OnKeyUp(KeyCodeEventArgs eventArgs);
    }
}

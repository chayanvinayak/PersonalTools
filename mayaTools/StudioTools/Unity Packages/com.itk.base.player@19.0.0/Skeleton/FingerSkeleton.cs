using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{

    [Flags]
    public enum DigitFlags
    {
        None = 0,
        Thumb = 1 << 0,
        Index = 1 << 1,
        Middle = 1 << 2,
        Ring = 1 << 3,
        Pinky = 1 << 4,
        All = -1,
    };

    public enum Digit
    {
        Thumb,
        Index,
        Middle,
        Ring,
        Pinky,
        COUNT,
        NONE = -1
    };

    public enum FingerFrame
    {
        Metacarpal,
        Proximal,
        Intermediate,
        Distal,
        Tip,
        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/FingerSkeleton")]
    [InspectorHelp("Exposes API for accessing finger bone transforms.",
                   "Also provides some higher level information about fingers, such as their length.")]
    public class FingerSkeleton : DependBehavior
    {
        [Depend(Flags = DependFlags.ProvidedSibling | DependFlags.ProvidedAncestor)] public Chirality Chirality;
        [Depend(Flags = DependFlags.Ancestor)] public HandSkeleton Hand;
        public Digit Digit;

        public Transform Metacarpal;
        public Transform Proximal;
        public Transform Intermediate;
        public Transform Distal;
        public Transform Tip;

        public float Confidence = 0.0f;

        public float Length
        {
            get
            {
                return Vector3.Distance(Tip.position, Distal.position) +
                       Vector3.Distance(Distal.position, Intermediate.position) +
                       Vector3.Distance(Intermediate.position, Proximal.position);
            }
        }

        public Transform GetTransform(FingerFrame frame)
        {
            switch (frame)
            {
                case FingerFrame.Metacarpal:
                    return Metacarpal;
                case FingerFrame.Proximal:
                    return Proximal;
                case FingerFrame.Intermediate:
                    return Intermediate;
                case FingerFrame.Distal:
                    return Distal;
                case FingerFrame.Tip:
                    return Tip;
                default:
                    return null;
            }
        }

        public HandFrame GetHandFrame(FingerFrame fingerFrame)
        {
            switch (Digit)
            {
                case Digit.Thumb:
                    return (HandFrame)((int)HandFrame.ThumbMetacarpal + fingerFrame);
                case Digit.Index:
                    if (fingerFrame == FingerFrame.Metacarpal) throw new Exception("Metacarpal is only available on Thumb and Pinky.");
                    return (HandFrame)((int)HandFrame.IndexProximal + fingerFrame - 1);
                case Digit.Middle:
                    if (fingerFrame == FingerFrame.Metacarpal) throw new Exception("Metacarpal is only available on Thumb and Pinky.");
                    return (HandFrame)((int)HandFrame.MiddleProximal + fingerFrame - 1);
                case Digit.Ring:
                    if (fingerFrame == FingerFrame.Metacarpal) throw new Exception("Metacarpal is only available on Thumb and Pinky.");
                    return (HandFrame)((int)HandFrame.RingProximal + fingerFrame - 1);
                case Digit.Pinky:
                    return (HandFrame)((int)HandFrame.PinkyMetacarpal + fingerFrame);
                default:
                    throw new Exception("Invalid FingerFrame");
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(FingerSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FingerSkeleton> { }
#endif

    }
}

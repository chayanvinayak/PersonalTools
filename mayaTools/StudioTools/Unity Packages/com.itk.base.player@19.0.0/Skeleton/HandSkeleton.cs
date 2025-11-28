using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum HandFrame
    {
        Wrist,
        ThumbMetacarpal,
        ThumbProximal,
        ThumbIntermediate,
        ThumbDistal,
        ThumbTip,
        IndexProximal,
        IndexIntermediate,
        IndexDistal,
        IndexTip,
        MiddleProximal,
        MiddleIntermediate,
        MiddleDistal,
        MiddleTip,
        RingProximal,
        RingIntermediate,
        RingDistal,
        RingTip,
        PinkyMetacarpal,
        PinkyProximal,
        PinkyIntermediate,
        PinkyDistal,
        PinkyTip,
        Palm,
        StablePinch,
        COUNT,
        NONE = -1
    }

    [Flags]
    public enum HandFrameFlags
    {
        None = 0,
        Wrist                  = 1 << 0,
        ThumbMetacarpal        = 1 << 1,
        ThumbProximal          = 1 << 2,
        ThumbIntermediate      = 1 << 3,
        ThumbDistal            = 1 << 4,
        ThumbTip               = 1 << 5,
        IndexProximal          = 1 << 6,
        IndexIntermediate      = 1 << 7,
        IndexDistal            = 1 << 8,
        IndexTip               = 1 << 9,
        MiddleProximal         = 1 << 10,
        MiddleIntermediate     = 1 << 11,
        MiddleDistal           = 1 << 12,
        MiddleTip              = 1 << 13,
        RingProximal           = 1 << 14,
        RingIntermediate       = 1 << 15,
        RingDistal             = 1 << 16,
        RingTip                = 1 << 17,
        PinkyMetacarpal        = 1 << 18,
        PinkyProximal          = 1 << 19,
        PinkyIntermediate      = 1 << 20,
        PinkyDistal            = 1 << 21,
        PinkyTip               = 1 << 22,
        Palm                   = 1 << 23,
        StablePinch            = 1 << 24,
        All = -1,
    }

    [AddComponentMenu("ITK/Base/Player/HandSkeleton")]
    [InspectorHelp("Exposes API for accessing information about a Hand's skeleton.",
                   "The HandSkeleton provides low level bone transforms as well as access to higher level information such as pinching and hand shape.")]
    public class HandSkeleton : DependBehavior
    {
        [Depend(Flags = DependFlags.ProvidedSibling | DependFlags.ProvidedAncestor)] public Chirality Chirality;
        [Depend(Flags = DependFlags.Ancestor)] public Skeleton Skeleton;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterThumb))] public FingerSkeleton Thumb;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterIndex))] public FingerSkeleton Index;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterMiddle))] public FingerSkeleton Middle;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterRing))] public FingerSkeleton Ring;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterPinky))] public FingerSkeleton Pinky;
        [Depend(Flags = DependFlags.Sibling)] public HandClassifier Classifier;
        [Depend(Flags = DependFlags.Sibling)] public HandSkeletonController Controller;

        public bool IsLeft => Chirality == Chirality.Left;

        public bool IsRight => Chirality == Chirality.Right;
        public Transform Palm;
        public Transform StablePinch;
        public Transform Wrist;

        private Dictionary<Digit, Latch<bool>> PinchingLatches = new Dictionary<Digit, Latch<bool>>();
        private Dictionary<Digit, Latch<bool>> WasPinchingLatches = new Dictionary<Digit, Latch<bool>>();
        private Dictionary<Digit, Latch<float>> PinchStrengthLatches = new Dictionary<Digit, Latch<float>>();

        public float Confidence = 0.0f;

        // Some convienence properties

        [InspectorProperty]
        public bool IsTracked => Confidence > 0.2f;

        public bool IsPinching(Digit digit) => GetPinchLatchFrom(PinchingLatches, digit).Update(Classifier.Pinch.ContainsKey(digit) && Classifier.Pinch[digit] == PinchClassification.PrimaryClosed, !IsTracked);

        public bool WasPinching(Digit digit) => GetPinchLatchFrom(WasPinchingLatches, digit).Update(Classifier.PreviousPinch.ContainsKey(digit) && Classifier.PreviousPinch[digit] == PinchClassification.PrimaryClosed, !IsTracked);

        public float PinchStrength(Digit digit) => GetStrengthLatch(digit).Update(Classifier.PinchStrength.ContainsKey(digit) ? Classifier.PinchStrength[digit] : 0f, !IsTracked);

        protected Latch<bool> GetPinchLatchFrom(Dictionary<Digit, Latch<bool>> latches, Digit digit)
        {
            if (!latches.ContainsKey(digit))
                latches[digit] = new Latch<bool>();
            return latches[digit];
        }
        protected Latch<float> GetStrengthLatch(Digit digit)
        {
            if (!PinchStrengthLatches.ContainsKey(digit))
                PinchStrengthLatches[digit] = new Latch<float>();
            return PinchStrengthLatches[digit];
        }
        bool FilterThumb(FingerSkeleton f) => f.Digit == Digit.Thumb;
        bool FilterIndex(FingerSkeleton f) => f.Digit == Digit.Index;
        bool FilterMiddle(FingerSkeleton f) => f.Digit == Digit.Middle;
        bool FilterRing(FingerSkeleton f) => f.Digit == Digit.Ring;
        bool FilterPinky(FingerSkeleton f) => f.Digit == Digit.Pinky;

        public FingerSkeleton GetFinger(Digit digit)
        {
            switch (digit)
            {
                case Digit.Thumb:
                    return Thumb;
                case Digit.Index:
                    return Index;
                case Digit.Middle:
                    return Middle;
                case Digit.Ring:
                    return Ring;
                case Digit.Pinky:
                    return Pinky;
                default:
                    return null;
            }
        }

        public Transform GetTransform(HandFrame frame)
        {
            switch (frame)
            {
                case HandFrame.ThumbMetacarpal:
                    return Thumb.Metacarpal;
                case HandFrame.ThumbProximal:
                    return Thumb.Proximal;
                case HandFrame.ThumbIntermediate:
                    return Thumb.Intermediate;
                case HandFrame.ThumbDistal:
                    return Thumb.Distal;
                case HandFrame.ThumbTip:
                    return Thumb.Tip;
                case HandFrame.IndexProximal:
                    return Index.Proximal;
                case HandFrame.IndexIntermediate:
                    return Index.Intermediate;
                case HandFrame.IndexDistal:
                    return Index.Distal;
                case HandFrame.IndexTip:
                    return Index.Tip;
                case HandFrame.MiddleProximal:
                    return Middle.Proximal;
                case HandFrame.MiddleIntermediate:
                    return Middle.Intermediate;
                case HandFrame.MiddleDistal:
                    return Middle.Distal;
                case HandFrame.MiddleTip:
                    return Middle.Tip;
                case HandFrame.RingProximal:
                    return Ring.Proximal;
                case HandFrame.RingIntermediate:
                    return Ring.Intermediate;
                case HandFrame.RingDistal:
                    return Ring.Distal;
                case HandFrame.RingTip:
                    return Ring.Tip;
                case HandFrame.PinkyMetacarpal:
                    return Pinky.Metacarpal;
                case HandFrame.PinkyProximal:
                    return Pinky.Proximal;
                case HandFrame.PinkyIntermediate:
                    return Pinky.Intermediate;
                case HandFrame.PinkyDistal:
                    return Pinky.Distal;
                case HandFrame.PinkyTip:
                    return Pinky.Tip;
                case HandFrame.Wrist:
                    return Wrist;
                case HandFrame.Palm:
                    return Palm;
                case HandFrame.StablePinch:
                    return StablePinch;
                default:
                    return null;
            }
        }

        public SkeletalFrame GetSkeletalFrame(HandFrame frame)
        {
            switch (frame)
            {
                case HandFrame.ThumbMetacarpal:
                    return IsLeft ? SkeletalFrame.LeftHandThumbMetacarpal : SkeletalFrame.RightHandThumbMetacarpal;
                case HandFrame.ThumbProximal:
                    return IsLeft ? SkeletalFrame.LeftHandThumbProximal : SkeletalFrame.RightHandThumbProximal;
                case HandFrame.ThumbIntermediate:
                    return IsLeft ? SkeletalFrame.LeftHandThumbIntermediate : SkeletalFrame.RightHandThumbIntermediate;
                case HandFrame.ThumbDistal:
                    return IsLeft ? SkeletalFrame.LeftHandThumbDistal : SkeletalFrame.RightHandThumbDistal;
                case HandFrame.ThumbTip:
                    return IsLeft ? SkeletalFrame.LeftHandThumbTip : SkeletalFrame.RightHandThumbTip;
                case HandFrame.IndexProximal:
                    return IsLeft ? SkeletalFrame.LeftHandIndexProximal : SkeletalFrame.RightHandIndexProximal;
                case HandFrame.IndexIntermediate:
                    return IsLeft ? SkeletalFrame.LeftHandIndexIntermediate : SkeletalFrame.RightHandIndexIntermediate;
                case HandFrame.IndexDistal:
                    return IsLeft ? SkeletalFrame.LeftHandIndexDistal : SkeletalFrame.RightHandIndexDistal;
                case HandFrame.IndexTip:
                    return IsLeft ? SkeletalFrame.LeftHandIndexTip : SkeletalFrame.RightHandIndexTip;
                case HandFrame.MiddleProximal:
                    return IsLeft ? SkeletalFrame.LeftHandMiddleProximal : SkeletalFrame.RightHandMiddleProximal;
                case HandFrame.MiddleIntermediate:
                    return IsLeft ? SkeletalFrame.LeftHandMiddleIntermediate : SkeletalFrame.RightHandMiddleIntermediate;
                case HandFrame.MiddleDistal:
                    return IsLeft ? SkeletalFrame.LeftHandMiddleDistal : SkeletalFrame.RightHandMiddleDistal;
                case HandFrame.MiddleTip:
                    return IsLeft ? SkeletalFrame.LeftHandMiddleTip : SkeletalFrame.RightHandMiddleTip;
                case HandFrame.RingProximal:
                    return IsLeft ? SkeletalFrame.LeftHandRingProximal : SkeletalFrame.RightHandRingProximal;
                case HandFrame.RingIntermediate:
                    return IsLeft ? SkeletalFrame.LeftHandRingIntermediate : SkeletalFrame.RightHandRingIntermediate;
                case HandFrame.RingDistal:
                    return IsLeft ? SkeletalFrame.LeftHandRingDistal : SkeletalFrame.RightHandRingDistal;
                case HandFrame.RingTip:
                    return IsLeft ? SkeletalFrame.LeftHandRingTip : SkeletalFrame.RightHandRingTip;
                case HandFrame.PinkyMetacarpal:
                    return IsLeft ? SkeletalFrame.LeftHandPinkyMetacarpal : SkeletalFrame.RightHandPinkyMetacarpal;
                case HandFrame.PinkyProximal:
                    return IsLeft ? SkeletalFrame.LeftHandPinkyProximal : SkeletalFrame.RightHandPinkyProximal;
                case HandFrame.PinkyIntermediate:
                    return IsLeft ? SkeletalFrame.LeftHandPinkyIntermediate : SkeletalFrame.RightHandPinkyIntermediate;
                case HandFrame.PinkyDistal:
                    return IsLeft ? SkeletalFrame.LeftHandPinkyDistal : SkeletalFrame.RightHandPinkyDistal;
                case HandFrame.PinkyTip:
                    return IsLeft ? SkeletalFrame.LeftHandPinkyTip : SkeletalFrame.RightHandPinkyTip;
                case HandFrame.Wrist:
                    return IsLeft ? SkeletalFrame.LeftHandWrist : SkeletalFrame.RightHandWrist;
                case HandFrame.Palm:
                    return IsLeft ? SkeletalFrame.LeftHandPalm : SkeletalFrame.RightHandPalm;
                case HandFrame.StablePinch:
                    return IsLeft ? SkeletalFrame.LeftHandStablePinch : SkeletalFrame.RightHandStablePinch;
                default:
                    return SkeletalFrame.NONE;
            }
        }

        public static HandFrame GetParentFrame(HandFrame frame)
        {
            switch (frame)
            {
                case HandFrame.ThumbMetacarpal:
                    return HandFrame.Wrist;
                case HandFrame.ThumbProximal:
                    return HandFrame.ThumbMetacarpal;
                case HandFrame.ThumbIntermediate:
                    return HandFrame.ThumbProximal;
                case HandFrame.ThumbDistal:
                    return HandFrame.ThumbIntermediate;
                case HandFrame.ThumbTip:
                    return HandFrame.ThumbDistal;
                case HandFrame.IndexProximal:
                    return HandFrame.Wrist;
                case HandFrame.IndexIntermediate:
                    return HandFrame.IndexProximal;
                case HandFrame.IndexDistal:
                    return HandFrame.IndexIntermediate;
                case HandFrame.IndexTip:
                    return HandFrame.IndexDistal;
                case HandFrame.MiddleProximal:
                    return HandFrame.Wrist;
                case HandFrame.MiddleIntermediate:
                    return HandFrame.MiddleProximal;
                case HandFrame.MiddleDistal:
                    return HandFrame.MiddleIntermediate;
                case HandFrame.MiddleTip:
                    return HandFrame.MiddleDistal;
                case HandFrame.RingProximal:
                    return HandFrame.Wrist;
                case HandFrame.RingIntermediate:
                    return HandFrame.RingProximal;
                case HandFrame.RingDistal:
                    return HandFrame.RingIntermediate;
                case HandFrame.RingTip:
                    return HandFrame.RingDistal;
                case HandFrame.PinkyMetacarpal:
                    return HandFrame.Wrist;
                case HandFrame.PinkyProximal:
                    return HandFrame.PinkyMetacarpal;
                case HandFrame.PinkyIntermediate:
                    return HandFrame.PinkyProximal;
                case HandFrame.PinkyDistal:
                    return HandFrame.PinkyIntermediate;
                case HandFrame.PinkyTip:
                    return HandFrame.PinkyDistal;
                case HandFrame.Palm:
                    return HandFrame.Wrist;
                case HandFrame.StablePinch:
                    return HandFrame.Wrist;
                default:
                    return HandFrame.NONE;
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandSkeleton> { }
#endif
    }
}

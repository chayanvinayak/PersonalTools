using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Flags]
    public enum HandOrientation
    {
        Unknown = 0,
        Upward = 1 << 0,
        Downward = 1 << 1,
        Inward = 1 << 2,
        Outward = 1 << 3,
        Forward = 1 << 4,
        Backward = 1 << 5,
    }

    [Flags]
    public enum HandPosition
    {
        None = 0,

        Bottom = 1 << 0,
        Low = 1 << 1,
        Middle = 1 << 2,
        High = 1 << 3,
        Top = 1 << 4,

        FarLeft = 1 << 5,
        Left = 1 << 6,
        Center = 1 << 7,
        Right = 1 << 8,
        FarRight = 1 << 9,
    }

    public enum ExtensionClassification
    {
        Extended,
        Relaxed,
        Curled
    }

    public enum AbductionClassification
    {
        None,
        Open,
        Relaxed,
        Closed
    }

    public enum PinchClassification
    {
        Inactive,
        SecondaryActive,
        PrimaryActive,
        SecondaryClosed,
        PrimaryClosed,
    }



    // https://en.wikipedia.org/wiki/List_of_gestures
    // https://en.wikipedia.org/wiki/Chinese_number_gestures
    public enum HandShape
    {
        None,
        Point, // just Index extended
        Corner, // Point + Thumb extended
        DoublePoint, // Index and Middle extended
        DoubleCorner, // DoublePoint + thumb extended
        Peace, // DoublePointing + scissors open
        // Three/BaseballGrip, // Peace + thumb extended
        //Tallon, // Index, Middle, Ring and Thumb extended / scissoring
        Paper, // All 4 finger extended / not scissoring
        // Four, // All 4 finger extended / scissoring
        // Five/Mountza, // - All 5 finger extended / scissoring
        Scout, // Index, Middle, Ring extended with thumb on pinky
        Flick, // just Middle extended
        Shaka, // aka HangLoose = Pinky and Thumb extended
        Love, // Pinky, Index, Thumb extended
        Horns, // Pinky, Index extended with thumb on middle
        Bomb, // All finger curled, thumb extended
        Fist, // All fingers Curled
        Ok, // thumb/pinky pinch + middle & ring extended (ignore pinky)

        // Fig?
        // TigerClaw?
        // Crossed?
        // Telescope
        // Dog, Index Dog???
        // Vulcan?
        // Pucker, This
        // Beckoning
    }

    [AddComponentMenu("ITK/Base/Player/HandClassifier")]
    [InspectorHelp("Provides high level classification of finger extension, abduction, hand pose, and hand shape.",
                   "HandClassifier takes the hand skeleton as input and does analysis of it to produce classifications that can be more easily consumed by applications than raw bone poses.")]
    public class HandClassifier : DependBehavior
    {
        [Depend(Flags = DependFlags.ProvidedSibling | DependFlags.ProvidedAncestor)] public Chirality Chirality;
        [Depend(Flags = DependFlags.Sibling | DependFlags.Ancestor)] public HandSkeleton Hand;
        [Depend(Flags = DependFlags.Sibling | DependFlags.Ancestor | DependFlags.Optional)] public HandSkeletonPinchDetector HandSkeletonPinchDetector;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public DebugVisualizer DebugVisualizer;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public EventRecorder EventRecorder;

        public bool EnableDebugVisuals = false;
        public Dictionary<(HandFrame from, HandFrame to), DistanceMetric> DistanceMetrics = new Dictionary<(HandFrame, HandFrame), DistanceMetric>();
        public HandOrientation PalmOrientationFlags;
        public HandOrientation ThumbOrientationFlags;
        public HandOrientation IndexOrientationFlags;
        public Vector2 ViewPosition;
        public HandPosition ViewPositionFlags;
        public Vector2 BodyPosition;
        public HandPosition BodyPositionFlags;
        public Dictionary<Digit, ExtensionClassification> Extension = new Dictionary<Digit, ExtensionClassification>();
        public Dictionary<Digit, AbductionClassification> Abduction = new Dictionary<Digit, AbductionClassification>();
        public Dictionary<Digit, PinchClassification> Pinch = new Dictionary<Digit, PinchClassification>();
        public Dictionary<Digit, PinchClassification> PreviousPinch = new Dictionary<Digit, PinchClassification>();
        public Dictionary<Digit, float> PinchStrength = new Dictionary<Digit, float>();

        public FilterParameters PinchDistanceFilter;
        public HandShape Shape;
        public bool OptimizeDistancesOnline = true;
        private float optimizedFingerLength = 0.1f; // default to 10cm
        public int PinchCounter = 0;
        public float PinchThresholdFactor = 1.0f;

        [InspectorProperty]
        public Vector3 WristVelocity { get; private set; }

        [InspectorProperty]
        public bool IsWristMoving => Hand && Hand.Confidence > 0.2f && WristMovingThreshold.GreaterThanThreshold;

        public List<IPinchDetector> PinchDetectorOverrides = new List<IPinchDetector>();

        Filter<Vector3> WristVelocityFilter;
        ThresholdHysteresis WristMovingThreshold;

        protected override void Start()
        {
            base.Start();
            if (EventRecorder) EventRecorder.AddTypeHandler(HandClassifierRecording.EventType, HandClassifierRecording.FromJson, null);

            PinchDistanceFilter = Hand.Skeleton.PinchDistanceFilter;
            WristVelocityFilter = Filters.Velocity<Vector3>(Hand.Skeleton.WristVelocityCutoff);
            WristMovingThreshold = new ThresholdHysteresis(Hand.Skeleton.WristMovingThreshold, Hand.Skeleton.WristMovingThreshold * 1.25f);

            CreateMetrics();
        }

        //public float dumpTime = 30;

        public void Update()
        {
            if (Hand.Confidence >= 0.9f)
            {
                var middleFingerLength = Hand.GetFinger(Digit.Middle).Length;
                // if it's not within 0.1cm - it's likely been re-calibrated to a new hand.
                if (Mathf.RoundToInt(middleFingerLength * 1000f) != Mathf.RoundToInt(optimizedFingerLength * 1000f))
                {
                    // We initially optimize the metrics based on the hand size.
                    // This assumes longer fingers == wider hands, which isn't nessessarily true, but Nimble doesn't give us finger widths.
                    //Debug.Log("Optimizing Distance Metrics: " + middleFingerLength);
                    OptimizeDistanceMetricsForHandSize(Hand.GetFinger(Digit.Middle).Length);
                    optimizedFingerLength = middleFingerLength;
                }
                else if (OptimizeDistancesOnline)
                {
                    // After the initial optimization we can refine via online calibration
                    // While a finger is considered pressed, we adjust the thresholds based on how closed the fingers actually got.
                    OptimizeDistanceMetricsOnline();
                }
            }

            //dumpTime -= Time.deltaTime;
            //if (dumpTime <= 0f && HandSkeleton.IsRight)
            //{
            //    DumpDistanceMetricsForPinch();
            //    dumpTime = 30f;
            //}

            UpdateMetrics();
            UpdateWristVelocity();
            ClassifyOrientation();
            ClassifyPosition();
            ClassifyExtension();
            ClassifyAbduction();
            ClassifyPinches();
            ClassifyShape();
            ApplyDebugVisualization();

            if (EventRecorder && Hand.Skeleton.EnableRecording && EventRecorder.IsRecording)
            {
                EventRecorder.RecordEvent(HandClassifierRecording.EventType, HandClassifierRecording.From(this));
                EventRecorder.RecordEvent(HandClassifierRecording.EventType, HandClassifierRecording.From(this));
            }
        }

        public void OptimizeDistanceMetricsOnline()
        {
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)], Digit.Index, 1);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexDistal)], Digit.Index, 2);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexTip)], Digit.Index, 3);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexDistal)], Digit.Index, 4);

            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleTip)], Digit.Middle, 1);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleDistal)], Digit.Middle, 2);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleTip)], Digit.Middle, 3);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleDistal)], Digit.Middle, 4);

            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingTip)], Digit.Ring, 1);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingDistal)], Digit.Ring, 2);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingTip)], Digit.Ring, 3);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingDistal)], Digit.Ring, 4);

            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyTip)], Digit.Pinky, 1);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyDistal)], Digit.Pinky, 2);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyTip)], Digit.Pinky, 3);
            OptimizeDistanceMetricOnline(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyDistal)], Digit.Pinky, 4);
        }

        private static void OptimizeDistanceMetricOnline(DistanceMetric dm, Digit digit, int jointIndex)
        {
            // FIXME: only do this if the finger confidence is high - requires a bug fix from Nimble
            // TODO: should this be orientation/position dependent?
            var pressedOffset = 0.005f; // half a cm
            var releaseOffset = dm.ReleasedThreshold - dm.PressedThreshold;
            var clampedDistance = Mathf.Max(dm.Distance, 0.0075f);
            if (dm.IsPressed && clampedDistance < dm.PressedThreshold - pressedOffset)
            {
                dm.PressedThreshold = Mathf.Lerp(dm.PressedThreshold, clampedDistance + pressedOffset, 0.01f);
                dm.ReleasedThreshold = dm.PressedThreshold + releaseOffset;
                //Debug.Log($"Optimizing {digit}/{jointIndex} pinch for {dm.PressedThreshold} because distance = {dm.Distance}");
            }
        }

        public void DumpDistanceMetricsForPinch()
        {
            var middleFingerLength = Hand.GetFinger(Digit.Middle).Length;

            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)], Digit.Index, 1, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexDistal)], Digit.Index, 2, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexTip)], Digit.Index, 3, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexDistal)], Digit.Index, 4, middleFingerLength);

            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleTip)], Digit.Middle, 1, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleDistal)], Digit.Middle, 2, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleTip)], Digit.Middle, 3, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleDistal)], Digit.Middle, 4, middleFingerLength);

            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingTip)], Digit.Ring, 1, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingDistal)], Digit.Ring, 2, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingTip)], Digit.Ring, 3, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingDistal)], Digit.Ring, 4, middleFingerLength);

            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyTip)], Digit.Pinky, 1, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyDistal)], Digit.Pinky, 2, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyTip)], Digit.Pinky, 3, middleFingerLength);
            DumpDistanceMetricForPinch(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyDistal)], Digit.Pinky, 4, middleFingerLength);
        }

        private static void DumpDistanceMetricForPinch(DistanceMetric dm, Digit digit, int jointIndex, float middleFingerLength)
        {
            Debug.Log($"Dumping {digit}/{jointIndex} pinch: {dm.PressedThreshold}, normalized: {dm.PressedThreshold / middleFingerLength}");
        }

        public void OptimizeDistanceMetricsForHandSize(float middleFingerLength)
        {
            // Pinch
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)], 0.13f, 1.113f, 0.40f, middleFingerLength, 0.005f, 0.005f);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexDistal)], 0.21f, 1.013f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexIntermediate)], 0.275f, 0.913f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexProximal)], 0.275f, 0.913f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexTip)], 0.21f, 1.113f, 0.40f, middleFingerLength, 0.005f, 0.005f);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexDistal)], 0.33f, 1.013f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexIntermediate)], 0.275f, 0.913f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexProximal)], 0.275f, 0.913f, 0.25f, middleFingerLength);

            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleTip)], 0.14f, 1.462f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleDistal)], 0.23f, 1.362f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleIntermediate)], 0.275f, 1.262f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleProximal)], 0.27f, 1.262f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleTip)], 0.23f, 1.462f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleDistal)], 0.27f, 1.362f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleIntermediate)], 0.275f, 1.262f, 0.25f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleProximal)], 0.275f, 1.262f, 0.25f, middleFingerLength);

            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingTip)], 0.13f, 1.578f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingDistal)], 0.20f, 1.478f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingIntermediate)], 0.25f, 1.378f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingProximal)], 0.25f, 1.378f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingTip)], 0.25f, 1.578f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingDistal)], 0.27f, 1.478f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingIntermediate)], 0.25f, 1.378f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingProximal)], 0.25f, 1.378f, 0.20f, middleFingerLength);

            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyTip)], 0.12f, 1.688f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyDistal)], 0.24f, 1.588f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyIntermediate)], 0.25f, 1.488f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyProximal)], 0.25f, 1.488f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyTip)], 0.32f, 1.688f, 0.40f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyDistal)], 0.36f, 1.588f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyIntermediate)], 0.25f, 1.488f, 0.20f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyProximal)], 0.25f, 1.488f, 0.20f, middleFingerLength);

            // Extension
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.ThumbTip, HandFrame.ThumbProximal)], 0.79f, 0.99f, 0.70f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.IndexTip, HandFrame.IndexProximal)], 0.45f, 0.885f, 0.70f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.MiddleTip, HandFrame.MiddleProximal)], 0.50f, 0.994f, 0.70f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.RingTip, HandFrame.RingProximal)], 0.465f, 0.94f, 0.70f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.PinkyTip, HandFrame.PinkyProximal)], 0.45f, 0.75f, 0.70f, middleFingerLength);

            // Abduction
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.IndexTip, HandFrame.MiddleTip)], 0.28f, 0.5f, 0.80f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.MiddleTip, HandFrame.RingTip)], 0.26f, 0.40f, 0.70f, middleFingerLength);
            SetOptimizedDistanceMetric(DistanceMetrics[(HandFrame.RingTip, HandFrame.PinkyTip)], 0.32f, 0.49f, 0.70f, middleFingerLength);
        }

        private void SetOptimizedDistanceMetric(DistanceMetric dm, float minNormalizedLength, float maxNormalizedLength, float activationFactor, float middleFingerLength, float deactivateOffset = 0.0075f, float releaseOffset = 0.0075f)
        {
            dm.PressedThreshold = PinchThresholdFactor * minNormalizedLength * middleFingerLength;
            dm.ReleasedThreshold = dm.PressedThreshold + releaseOffset;
            dm.ActivationThreshold = Mathf.Lerp(dm.PressedThreshold, maxNormalizedLength * middleFingerLength, activationFactor);
            dm.DeactivationThreshold = dm.ActivationThreshold + deactivateOffset;
            if (PinchDistanceFilter != null) dm.CreateDistanceFilter = () => PinchDistanceFilter.CreateFilter<float>();
        }

        void CreateMetrics()
        {
            // Pinch
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Index.Tip, FocusStartBias = 0.20f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleTip)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Middle.Tip, FocusStartBias = 0.25f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingTip)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Ring.Tip, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyTip)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Pinky.Tip, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexDistal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Index.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleDistal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Middle.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingDistal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Ring.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyDistal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Pinky.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Index.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Middle.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Ring.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Pinky.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexProximal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Index.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleProximal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Middle.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingProximal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Ring.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyProximal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Pinky.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexTip)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Index.Tip, FocusStartBias = 0.3f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleTip)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Middle.Tip, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingTip)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Ring.Tip, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyTip)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Pinky.Tip, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexDistal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Index.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleDistal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Middle.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingDistal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Ring.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyDistal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Pinky.Distal, FocusStartBias = 0.35f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Index.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Middle.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Ring.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyIntermediate)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Pinky.Intermediate, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.IndexProximal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Index.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.MiddleProximal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Middle.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.RingProximal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Ring.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.ThumbDistal, HandFrame.PinkyProximal)] = new DistanceMetric() { Start = Hand.Thumb.Distal, End = Hand.Pinky.Proximal, FocusStartBias = 0.5f };

            // Extension
            DistanceMetrics[(HandFrame.ThumbTip, HandFrame.ThumbProximal)] = new DistanceMetric() { Start = Hand.Thumb.Tip, End = Hand.Thumb.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.IndexTip, HandFrame.IndexProximal)] = new DistanceMetric() { Start = Hand.Index.Tip, End = Hand.Index.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.MiddleTip, HandFrame.MiddleProximal)] = new DistanceMetric() { Start = Hand.Middle.Tip, End = Hand.Middle.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.RingTip, HandFrame.RingProximal)] = new DistanceMetric() { Start = Hand.Ring.Tip, End = Hand.Ring.Proximal, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.PinkyTip, HandFrame.PinkyProximal)] = new DistanceMetric() { Start = Hand.Pinky.Tip, End = Hand.Pinky.Proximal, FocusStartBias = 0.5f };

            // Abduction
            DistanceMetrics[(HandFrame.IndexTip, HandFrame.MiddleTip)] = new DistanceMetric() { Start = Hand.Index.Tip, End = Hand.Middle.Tip, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.MiddleTip, HandFrame.RingTip)] = new DistanceMetric() { Start = Hand.Middle.Tip, End = Hand.Ring.Tip, FocusStartBias = 0.5f };
            DistanceMetrics[(HandFrame.RingTip, HandFrame.PinkyTip)] = new DistanceMetric() { Start = Hand.Ring.Tip, End = Hand.Pinky.Tip, FocusStartBias = 0.5f };

            OptimizeDistanceMetricsForHandSize(optimizedFingerLength); // Default middle finger length estimate - after we get confidence, we'll re-measure it.
        }

        void UpdateMetrics()
        {
            foreach (var m in DistanceMetrics.Values)
            {
                m.Update();
            }
        }

        void UpdateWristVelocity()
        {
            WristVelocity = WristVelocityFilter(Hand.Wrist.position, Time.deltaTime);
            WristMovingThreshold.Update(WristVelocity.magnitude);
        }

        void ClassifyOrientation()
        {
            var isLeft = Hand.IsLeft;
            var forwardDirection = Hand.Skeleton.Head.CenterEye.TransformDirection(Vector3.forward);
            forwardDirection.y = 0; // ignore head pitch
            forwardDirection.Normalize();
            var inwardDirection = Vector3.Cross(forwardDirection, Vector3.up) * (isLeft ? -1 : 1);

            var palmVector = Hand.Palm.TransformDirection(Vector3.up) * (isLeft ? 1 : -1);
            var thumbVector = Hand.Palm.TransformDirection(Vector3.forward) * (isLeft ? -1 : 1);
            var indexVector = Hand.Palm.TransformDirection(Vector3.right) * (isLeft ? -1 : 1);
            PalmOrientationFlags = ClassifyOrientation(palmVector, inwardDirection, forwardDirection);
            ThumbOrientationFlags = ClassifyOrientation(thumbVector, inwardDirection, forwardDirection);
            IndexOrientationFlags = ClassifyOrientation(indexVector, inwardDirection, forwardDirection);
        }

        void ClassifyPosition()
        {
            SetViewPosition(Hand.Index.Intermediate.position);
            SetBodyPosition(Hand.Index.Intermediate.position);
        }

        // cache to avoid allocs
        float[] horizontalThresholds = new float[4];
        float[] verticalThresholds = new float[4];

        void SetViewPosition(Vector3 position)
        {
            var localDirection = Vector3.Normalize(Hand.Skeleton.Head.CenterEye.InverseTransformPoint(position));
            HandPosition pos = HandPosition.None;

            horizontalThresholds[0] = -0.35f + ((ViewPositionFlags & HandPosition.FarLeft) != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Left) != 0 ? -0.05f : 0f);
            horizontalThresholds[1] = -0.2f  + ((ViewPositionFlags & HandPosition.Left)    != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Center)   != 0 ? -0.05f : 0f);
            horizontalThresholds[2] = 0.2f + ((ViewPositionFlags & HandPosition.Center)  != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Right)    != 0 ? -0.05f : 0f);
            horizontalThresholds[3] = 0.35f + ((ViewPositionFlags & HandPosition.Right) != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.FarRight) != 0 ? -0.05f : 0f);
            verticalThresholds[0] = -0.35f + ((ViewPositionFlags & HandPosition.Bottom) != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Low) != 0 ? -0.05f : 0f);
            verticalThresholds[1] = -0.2f + ((ViewPositionFlags & HandPosition.Low) != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Middle) != 0 ? -0.05f : 0f);
            verticalThresholds[2] = 0.0f   + ((ViewPositionFlags & HandPosition.Middle) != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.High)   != 0 ? -0.05f : 0f);
            verticalThresholds[3] = 0.15f  + ((ViewPositionFlags & HandPosition.High)   != 0 ? 0.05f : 0f) + ((ViewPositionFlags & HandPosition.Top)    != 0 ? -0.05f : 0f);

            ViewPosition.x = Mathf.InverseLerp(horizontalThresholds[0], horizontalThresholds[3], localDirection.x);
            ViewPosition.y = Mathf.InverseLerp(verticalThresholds[0], verticalThresholds[3], localDirection.y);

            if (localDirection.z > 0.0f)
            {
                pos |= (localDirection.x < horizontalThresholds[0]) ? HandPosition.FarLeft :
                       (localDirection.x < horizontalThresholds[1]) ? HandPosition.Left :
                       (localDirection.x < horizontalThresholds[2]) ? HandPosition.Center :
                       (localDirection.x < horizontalThresholds[3]) ? HandPosition.Right :
                                                                      HandPosition.FarRight;

                pos |= (localDirection.y < verticalThresholds[0]) ? HandPosition.Bottom :
                       (localDirection.y < verticalThresholds[1]) ? HandPosition.Low :
                       (localDirection.y < verticalThresholds[2]) ? HandPosition.Middle :
                       (localDirection.y < verticalThresholds[3]) ? HandPosition.High :
                                                                    HandPosition.Top;
            }

            ViewPositionFlags = pos;
        }

        void SetBodyPosition(Vector3 position)
        {
            var localDirection = Vector3.Normalize(Hand.Skeleton.Torso.Chest.InverseTransformPoint(position));
            HandPosition pos = HandPosition.None;

            horizontalThresholds[0] = -0.6f + ((BodyPositionFlags & HandPosition.FarLeft) != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Left) != 0 ? -0.05f : 0f);
            horizontalThresholds[1] = -0.25f + ((BodyPositionFlags & HandPosition.Left)    != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Center)   != 0 ? -0.05f : 0f);
            horizontalThresholds[2] = 0.25f  + ((BodyPositionFlags & HandPosition.Center)  != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Right)    != 0 ? -0.05f : 0f);
            horizontalThresholds[3] = 0.6f + ((BodyPositionFlags & HandPosition.Right) != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.FarRight) != 0 ? -0.05f : 0f);
            verticalThresholds[0] = -0.4f + ((BodyPositionFlags & HandPosition.Bottom) != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Low) != 0 ? -0.05f : 0f);
            verticalThresholds[1] = -0.15f + ((BodyPositionFlags & HandPosition.Low)    != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Middle) != 0 ? -0.05f : 0f);
            verticalThresholds[2] = 0.3f + ((BodyPositionFlags & HandPosition.Middle) != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.High) != 0 ? -0.05f : 0f);
            verticalThresholds[3] = 0.45f + ((BodyPositionFlags & HandPosition.High) != 0 ? 0.05f : 0f) + ((BodyPositionFlags & HandPosition.Top) != 0 ? -0.05f : 0f);

            BodyPosition.x = Mathf.InverseLerp(horizontalThresholds[0], horizontalThresholds[3], localDirection.x);
            BodyPosition.y = Mathf.InverseLerp(verticalThresholds[0], verticalThresholds[3], localDirection.y);

            pos |= (-localDirection.z < horizontalThresholds[0]) ? HandPosition.FarLeft :
                   (-localDirection.z < horizontalThresholds[1]) ? HandPosition.Left :
                   (-localDirection.z < horizontalThresholds[2]) ? HandPosition.Center :
                   (-localDirection.z < horizontalThresholds[3]) ? HandPosition.Right :
                                                                   HandPosition.FarRight;

            pos |= (-localDirection.x < verticalThresholds[0]) ? HandPosition.Bottom :
                   (-localDirection.x < verticalThresholds[1]) ? HandPosition.Low :
                   (-localDirection.x < verticalThresholds[2]) ? HandPosition.Middle :
                   (-localDirection.x < verticalThresholds[3]) ? HandPosition.High :
                                                                 HandPosition.Top;

            BodyPositionFlags = pos;
        }

        HandOrientation ClassifyOrientation(Vector3 vector, Vector3 inward, Vector3 forward)
        {
            float threshold = 0.70f;
            var orientation = HandOrientation.Unknown;
            // TODO: this should have hysterisis
            // TODO: should not have 'gaps' between them
            if (Vector3.Distance(vector, Vector3.up) < threshold) orientation |= HandOrientation.Upward;
            if (Vector3.Distance(vector, Vector3.down) < threshold) orientation |= HandOrientation.Downward;
            if (Vector3.Distance(vector, inward) < threshold) orientation |= HandOrientation.Inward;
            if (Vector3.Distance(vector, -inward) < threshold) orientation |= HandOrientation.Outward;
            if (Vector3.Distance(vector, forward) < threshold) orientation |= HandOrientation.Forward;
            if (Vector3.Distance(vector, -forward) < threshold) orientation |= HandOrientation.Backward;

            return orientation;
        }

        void ClassifyExtension()
        {
            for (Digit d = Digit.Thumb; d < Digit.COUNT; d++)
            {
                var handFrame1 = Hand.GetFinger(d).GetHandFrame(FingerFrame.Tip);
                var handFrame2 = Hand.GetFinger(d).GetHandFrame(FingerFrame.Proximal);
                var metric = DistanceMetrics[(handFrame1, handFrame2)];
                var classification = metric.IsPressed ? ExtensionClassification.Curled :
                                     metric.IsActive ? ExtensionClassification.Relaxed :
                                                        ExtensionClassification.Extended;
                Extension[d] = classification;
            }

            // The thumb is a pain - it generally won't press via tip to proximal unless the hand is open, so we consider it Curled if
            // it's pressing on various finger frames while otherwise Relaxed
            ConsiderThumbCurledIfNearFingers();
        }

        void ClassifyAbduction()
        {
            for (Digit d = Digit.Thumb; d < Digit.Pinky; d++)
            {
                Digit d2 = d + 1;
                DistanceMetric metric;
                // We special case the thumb, but otherwise go tip to tip.
                if (d == Digit.Thumb)
                    metric = DistanceMetrics[(Hand.Thumb.GetHandFrame(FingerFrame.Tip), Hand.Index.GetHandFrame(FingerFrame.Intermediate))];
                else
                    metric = DistanceMetrics[(Hand.GetFinger(d).GetHandFrame(FingerFrame.Tip), Hand.GetFinger(d2).GetHandFrame(FingerFrame.Tip))];

                var classification = AbductionClassification.None;
                if ((d == Digit.Thumb || Extension[d] == ExtensionClassification.Extended) &&
                    Extension[d2] == ExtensionClassification.Extended)
                {
                    classification = metric.IsPressed ? AbductionClassification.Closed :
                                     metric.IsActive ? AbductionClassification.Relaxed :
                                                        AbductionClassification.Open;
                }

                Abduction[d] = classification;
            }
        }

        void ClassifyPinches()
        {
            PreviousPinch = new Dictionary<Digit, PinchClassification>(Pinch);
            for (Digit d = Digit.Index; d <= Digit.Pinky; d++)
            {
                var pd = GetPinchDetectorForDigit(d);
                PinchStrength[d] = pd.GetPinchStrength(d);
                Pinch[d] = PinchStrength[d] > 0.99f ? PinchClassification.PrimaryClosed :
                           PinchStrength[d] > 0f    ? PinchClassification.PrimaryActive :
                                                      PinchClassification.Inactive;
            }
        }

        // The Shape is independent of orientation, this gets combined with orientation to form Pose
        void ClassifyShape()
        {
            Shape = HandShape.None;

            //Point -  just Index extended
            if (Extension[Digit.Index] != ExtensionClassification.Curled &&
                Extension[Digit.Middle] != ExtensionClassification.Extended &&
                Extension[Digit.Ring] != ExtensionClassification.Extended &&
                Extension[Digit.Pinky] != ExtensionClassification.Extended &&
                Pinch[Digit.Index] != PinchClassification.PrimaryClosed)
            {
                Shape = HandShape.Point;
            }

            // Corner - Index and Thumb extended
            if (Shape == HandShape.Point &&
                Abduction[Digit.Thumb] == AbductionClassification.Open &&
                Extension[Digit.Thumb] == ExtensionClassification.Extended)
            {
                Shape = HandShape.Corner;
            }

            //DoublePoint - Index and Middle extended
            if (Extension[Digit.Index] == ExtensionClassification.Extended &&
                Extension[Digit.Middle] == ExtensionClassification.Extended &&
                Extension[Digit.Ring] != ExtensionClassification.Extended &&
                Extension[Digit.Pinky] != ExtensionClassification.Extended &&
                Pinch[Digit.Index] != PinchClassification.PrimaryClosed)
            {
                Shape = HandShape.DoublePoint;
            }

            // DoublePoint - Index and Thumb extended
            if (Shape == HandShape.DoublePoint &&
                Abduction[Digit.Thumb] == AbductionClassification.Open &&
                Extension[Digit.Thumb] == ExtensionClassification.Extended)
            {
                Shape = HandShape.DoubleCorner;
            }

            //Peace - DoublePointing + scissors open
            if (Shape == HandShape.DoublePoint &&
                Abduction[Digit.Index] == AbductionClassification.Open)
            {
                Shape = HandShape.Peace;
            }

            //Paper - All 4 finger extended
            if (Extension[Digit.Index] == ExtensionClassification.Extended &&
                Extension[Digit.Middle] == ExtensionClassification.Extended &&
                Extension[Digit.Ring] == ExtensionClassification.Extended &&
                Extension[Digit.Pinky] == ExtensionClassification.Extended &&
                (Pinch[Digit.Index] != PinchClassification.PrimaryActive && Pinch[Digit.Index] != PinchClassification.PrimaryClosed) &&
                (Pinch[Digit.Middle] != PinchClassification.PrimaryActive && Pinch[Digit.Middle] != PinchClassification.PrimaryClosed) &&
                (Pinch[Digit.Ring] != PinchClassification.PrimaryActive && Pinch[Digit.Ring] != PinchClassification.PrimaryClosed) &&
                (Pinch[Digit.Pinky] != PinchClassification.PrimaryActive && Pinch[Digit.Pinky] != PinchClassification.PrimaryClosed))
            {
                Shape = HandShape.Paper;
            }

            //Scouts - Index, Middle, Ring extended with thumb on pinky
            if (Extension[Digit.Index] == ExtensionClassification.Extended &&
                Extension[Digit.Middle] == ExtensionClassification.Extended &&
                Extension[Digit.Ring] == ExtensionClassification.Extended &&
                Extension[Digit.Pinky] != ExtensionClassification.Extended &&
                Pinch[Digit.Pinky] > PinchClassification.Inactive)
            {
                Shape = HandShape.Scout;
            }

            //Flick - just Middle extended
            if (Extension[Digit.Index] != ExtensionClassification.Extended &&
                Extension[Digit.Middle] == ExtensionClassification.Extended &&
                Extension[Digit.Ring] == ExtensionClassification.Curled &&
                Extension[Digit.Pinky] == ExtensionClassification.Curled &&
                Pinch[Digit.Middle] == PinchClassification.Inactive)
            {
                Shape = HandShape.Flick;
            }

            //Shaka - Pinky and Thumb extended
            if (Extension[Digit.Index] == ExtensionClassification.Curled &&
                Extension[Digit.Middle] == ExtensionClassification.Curled &&
                Extension[Digit.Ring] == ExtensionClassification.Curled &&
                Extension[Digit.Pinky] != ExtensionClassification.Curled &&
                Extension[Digit.Thumb] != ExtensionClassification.Curled)
            {
                Shape = HandShape.Shaka;
            }

            //Love - Pinky, Index, Thumb extended
            if (Extension[Digit.Index] == ExtensionClassification.Extended &&
                Extension[Digit.Middle] != ExtensionClassification.Extended &&
                Extension[Digit.Ring] != ExtensionClassification.Extended &&
                Extension[Digit.Pinky] == ExtensionClassification.Extended &&
                Extension[Digit.Thumb] != ExtensionClassification.Curled &&
                (Abduction[Digit.Thumb] == AbductionClassification.Open || Abduction[Digit.Thumb] == AbductionClassification.Relaxed))
            {
                Shape = HandShape.Love;
            }

            //Horns - Pinky, Index extended with thumb on middle
            if (Extension[Digit.Index] == ExtensionClassification.Extended &&
                Extension[Digit.Middle] != ExtensionClassification.Extended &&
                Extension[Digit.Ring] != ExtensionClassification.Extended &&
                Extension[Digit.Pinky] == ExtensionClassification.Extended &&
                (Pinch[Digit.Middle] > PinchClassification.Inactive || Pinch[Digit.Ring] > PinchClassification.Inactive))
            {
                Shape = HandShape.Horns;
            }

            //Bomb - All finger curled, thumb extended
            if (Extension[Digit.Index] == ExtensionClassification.Curled &&
                Extension[Digit.Middle] == ExtensionClassification.Curled &&
                Extension[Digit.Ring] == ExtensionClassification.Curled &&
                Extension[Digit.Pinky] == ExtensionClassification.Curled &&
                Extension[Digit.Thumb] != ExtensionClassification.Curled)
            {
                Shape = HandShape.Bomb;
            }

            //Fist - All fingers Curled
            if (Extension[Digit.Index] == ExtensionClassification.Curled &&
                Extension[Digit.Middle] == ExtensionClassification.Curled &&
                Extension[Digit.Ring] == ExtensionClassification.Curled &&
                Extension[Digit.Pinky] == ExtensionClassification.Curled &&
                Extension[Digit.Thumb] == ExtensionClassification.Curled)
            {
                Shape = HandShape.Fist;
            }


            //Ok - thumb/pinky pinch + middle & ring extended (ignore pinky)
            if (Extension[Digit.Index] != ExtensionClassification.Extended &&
                Extension[Digit.Middle] == ExtensionClassification.Extended &&
                Extension[Digit.Ring] != ExtensionClassification.Curled &&
                Pinch[Digit.Index] == PinchClassification.PrimaryClosed)
            {
                Shape = HandShape.Ok;
            }
        }

        void ConsiderThumbCurledIfNearFingers()
        {
            if (Extension[Digit.Thumb] == ExtensionClassification.Relaxed)
            {
                var thumbToIndexTip = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)];
                var thumbToMiddleTip = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleTip)];
                var thumbToRingTip = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.RingTip)];
                var thumbToPinkyTip = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.PinkyTip)];
                var thumbToIndexDistal = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexDistal)];
                var thumbToMiddleDistal = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleDistal)];
                var thumbToIndexIntermediate = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexIntermediate)];
                var thumbToMiddleIntermediate = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.MiddleIntermediate)];

                if (thumbToIndexTip.IsPressed ||
                    thumbToMiddleTip.IsPressed ||
                    thumbToRingTip.IsActive ||
                    thumbToPinkyTip.IsActive ||
                    thumbToIndexDistal.IsPressed ||
                    thumbToMiddleDistal.IsPressed ||
                    thumbToIndexIntermediate.IsPressed ||
                    thumbToMiddleIntermediate.IsPressed)
                {
                    Extension[Digit.Thumb] = ExtensionClassification.Curled;
                }
            }
        }

        void ApplyDebugVisualization()
        {
            if (EnableDebugVisuals && DebugVisualizer)
            {
                HandClassifier classifier = Hand.Classifier;
                var debugText = Hand.IsLeft ? DebugText.Left : DebugText.Right;

                DebugVisualizer.DrawText("Palm Orientation: " + PalmOrientationFlags, debugText);
                DebugVisualizer.DrawText("Thumb Orientation: " + ThumbOrientationFlags, debugText);
                DebugVisualizer.DrawText("Index Orientation: " + IndexOrientationFlags, debugText);
                DebugVisualizer.DrawText("View Position: " + ViewPositionFlags, debugText);
                DebugVisualizer.DrawText("Body Position: " + BodyPositionFlags, debugText);
                DebugVisualizer.DrawText("Extension: " + string.Join(" / ", from kvp in Extension
                                                                             group kvp.Key by kvp.Value into g
                                                                             select g.Key + ": " + string.Join(", ", g)), debugText);

                DebugVisualizer.DrawText("Abduction: " + string.Join(" / ", from kvp in Abduction
                                                                             group kvp.Key by kvp.Value into g
                                                                             select g.Key + ": " + string.Join(", ", g)), debugText);

                DebugVisualizer.DrawText("Pinch: " + string.Join(" / ", from kvp in Pinch
                                                                         group kvp.Key by kvp.Value into g
                                                                         select g.Key + ": " + string.Join(", ", g)), debugText);
                DebugVisualizer.DrawText("Pinch Counter: " + PinchCounter, debugText);
                DebugVisualizer.DrawText("Shape: " + Shape, debugText);
                var dv = DebugVisualizer;

                var dm = DistanceMetrics[(HandFrame.ThumbTip, HandFrame.IndexTip)];
                var focus = Vector3.Lerp(dm.StartPosition, dm.EndPosition, 0.5f);
                var fwd = Hand.IsLeft ? Hand.Palm.transform.up : -Hand.Palm.transform.up;
                dv.DrawPoint(focus + fwd * 0.01f, dm.FilteredDistance, dm.FilteredDistance < 0f ? Color.red : Color.yellow);
                if (Pinch[Digit.Index] == PinchClassification.PrimaryClosed)
                    dv.DrawPoint(focus + fwd * 0.1f, 0.01f, Color.green);
                if (Pinch[Digit.Index] == PinchClassification.PrimaryActive)
                    dv.DrawPoint(focus + fwd * 0.1f, 0.01f, Color.yellow);
                else
                    dv.DrawPoint(focus + fwd * 0.1f, 0.01f, Color.red);
            }
        }

        IPinchDetector GetPinchDetectorForDigit(Digit digit)
        {
            float maxConfidence = 0f;
            IPinchDetector overrider = null;
            foreach (var pinchDetector in PinchDetectorOverrides)
            {
                float confidence = pinchDetector.GetPinchConfidence(digit);
                if (confidence > maxConfidence)
                {
                    overrider = pinchDetector;
                    maxConfidence = confidence;
                }
            }

            if (overrider == null || HandSkeletonPinchDetector.GetPinchConfidence(digit) > maxConfidence)
                return HandSkeletonPinchDetector;
            return overrider;
        }

        public void AddPinchDetector(IPinchDetector pinchDetector)
        {
            PinchDetectorOverrides.Add(pinchDetector);
            PinchDetectorOverrides.Sort((d1, d2) => -d1.GetDetectorPriority().CompareTo(d2.GetDetectorPriority()));
        }

        public void RemovePinchDetector(IPinchDetector pinchDetector)
        {
            PinchDetectorOverrides.Remove(pinchDetector);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandClassifier))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandClassifier> { }
#endif
    }
}

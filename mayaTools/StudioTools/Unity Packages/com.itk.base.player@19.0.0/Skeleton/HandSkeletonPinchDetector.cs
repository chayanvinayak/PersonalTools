using System;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public interface IPinchDetector
    {
        float GetPinchStrength(Digit finger);
        float GetPinchConfidence(Digit finger);
        //Priority is a tie-breaker if confidence is the same for multiple detectors
        int GetDetectorPriority();
    }

    [Serializable]
    [AddComponentMenu("ITK/Base/Player/FingerPinchDetector")]
    public class FingerPinchDetector
    {
        public static int PointsPerSegment = 4; // increase to get better accuracy, at more cost.
        public static float DistalBiasFactor = 0.45f; // distal is X% bigger than tip

        // input
        public float InitiatedDistance = 0.06f;
        public float MinInitiatedDistance = 0.03f;
        public float PressedDistance = 0.015f;
        public float MinPressedDistance = 0.0075f;
        public float ReleaseOffset = 0.0075f;
        public float Confidence = 1.0f;
        public float InitiatedDistanceBlendFactor = 0.2f;
        public float PressedDistanceBlendFactor = 0.3f;
        public float DistanceVelocityThreshold = 0.01f;
        public float ConfidenceThreshold = 0.65f;

        // output
        public float Distance { get; private set; } // filtered
        public float UnlatchedStrength { get; private set; } // filtered, but without latching
        public float RawStrength { get; private set; } // without filtering
        public float Strength { get; private set; }
        public float DistanceVelocity { get; private set; }

        public bool IsInitiated => Strength > 0.0f;
        public bool IsPinching => Mathf.Approximately(Strength, 1.0f);

        Latch<float> strengthLatch = new Latch<float>(0f);
        Filter<float> distFilter;
        Filter<float> distVelocityFilter;
        float initialPressedDistance, initialInitiatedDistance;
        bool wasPinching;

        public FingerPinchDetector(DoubleExponentialParameters distFilterParams, float distVelocityFilterCutoff)
        {
            distFilter = Filters.DoubleExponential<float>(distFilterParams);
            distVelocityFilter = Filters.Velocity<float>(distVelocityFilterCutoff);
            initialPressedDistance = PressedDistance;
            initialInitiatedDistance = InitiatedDistance;
        }

        // returns 1.0 if pinching, 0.0 if at InitiatedDistance
        public float Update((Vector3 tip, Vector3 distal) thumb, (Vector3 tip, Vector3 distal) finger, float dt)
        {
            var unfilteredDistance = DistanceBetweenFingers(thumb, finger);
            DistanceVelocity = distVelocityFilter(unfilteredDistance, dt);
            Distance = Mathf.Min(distFilter(unfilteredDistance, dt), unfilteredDistance); // we filter the distance with a DE filter to add overshoot (only in the smaller direction) - this helps with rapid pinching
            var initialDistance = Mathf.Lerp(initialInitiatedDistance, InitiatedDistance, Confidence);
            var pressedDistance = Mathf.Lerp(initialPressedDistance, PressedDistance, Confidence);
            var releaseDistance = pressedDistance + ReleaseOffset;
            wasPinching = IsPinching || (wasPinching && IsInitiated);
            var hysterPressedDistance = wasPinching ? releaseDistance : pressedDistance;
            initialDistance = Mathf.Max(initialDistance, hysterPressedDistance + 0.015f);
            RawStrength = Mathf.InverseLerp(initialDistance, hysterPressedDistance, unfilteredDistance);
            UnlatchedStrength = Mathf.InverseLerp(initialDistance, hysterPressedDistance, Distance);
            Strength = strengthLatch.Update(UnlatchedStrength, Confidence < ConfidenceThreshold);

            // Consider these ranges:
            //  |
            //  |-I
            //  |  } if distance velocity is low, it indicates I is too big/small, so shift I toward D.
            //  |    we don't want online calibration to have a lasting effect, so relaxing P back towards initial P.
            //  |-R
            //  |  } if currently pressing, we're on the verge of losing the press - possibly due to overfitting the online calibration.
            //  |    relaxing P back towards initial P may help us hold the pinch
            //  |-P
            //  |  } we are solidly pressing, so we can shrink P toward D
            //  |    TODO: consider shrinking ReleaseOffset in this case
            if (Distance < pressedDistance && Confidence >= ConfidenceThreshold) // below P
            {
                // slowly blend to current result
                PressedDistance = Mathf.Lerp(PressedDistance, Distance, PressedDistanceBlendFactor * dt);
            }
            else
            {
                // slowly blend back to default setting at a slower rate
                PressedDistance = Mathf.Lerp(PressedDistance, initialPressedDistance, PressedDistanceBlendFactor * dt * 0.5f);
            }
            PressedDistance = Mathf.Clamp(PressedDistance, MinPressedDistance, initialPressedDistance);

            if (Distance > releaseDistance && Mathf.Abs(DistanceVelocity) < DistanceVelocityThreshold) // above R & not moving
            {
                if (Confidence >= ConfidenceThreshold)
                {
                    // If we have good confidence, then slowly bring I towards D
                    InitiatedDistance = Mathf.Lerp(InitiatedDistance, Distance, InitiatedDistanceBlendFactor * dt);
                }
                else
                {
                    // If we don't have good confidence, then slowly bring I towards the initial I
                    InitiatedDistance = Mathf.Lerp(InitiatedDistance, initialInitiatedDistance, InitiatedDistanceBlendFactor * dt * 0.5f);
                }
                InitiatedDistance = Mathf.Clamp(InitiatedDistance, MinInitiatedDistance, initialInitiatedDistance);
            }

            return Strength;
        }

        // This is an approximate distance, which is cheaper than the exact distance and good enough for this purpose
        float DistanceBetweenFingers((Vector3 tip, Vector3 distal) thumb, (Vector3 tip, Vector3 distal) finger)
        {
            float delta = 1.0f / PointsPerSegment;
            float wdelta = DistalBiasFactor / PointsPerSegment;
            float distance = float.MaxValue; // TODO: optimize with sqr distances
            // minimum distance between all of the points that approximate p1 vs p2
            for (int i = 0; i < PointsPerSegment; ++i)
            {
                var s1p = Vector3.Lerp(thumb.tip, thumb.distal, delta * i); // TODO: optimize this by adding the delta
                for (int j = 0; j < PointsPerSegment; ++j)
                {
                    var s2p = Vector3.Lerp(finger.tip, finger.distal, delta * j); // TODO: optimize this by adding the delta
                    var sd = Vector3.Distance(s1p, s2p) - PressedDistance * 0.5f * wdelta * i - PressedDistance * 0.5f * wdelta * j; // simulate a wedge shape
                    distance = Mathf.Min(distance, sd);
                }
            }
            return distance;
        }
    }

    [InspectorHelp("A pinch detector that determines pinch state from the hand skeleton bones.",
                   "This is the default pinch detector, however hand tracking device are able to override this with device-specific pinch detection.")]
    public class HandSkeletonPinchDetector : DependBehavior, IPinchDetector
    {
        [Depend(Flags = DependFlags.ProvidedSibling | DependFlags.ProvidedAncestor)] public Chirality Chirality;
        [Depend(Flags = DependFlags.Sibling | DependFlags.Ancestor)] public HandSkeleton Hand;

        public DoubleExponentialParameters DistanceFilter;
        public float DistanceVelocityFilterCutoff = 1.0f;
        public float InitiatedDistance = 0.06f;
        public float MinInitiatedDistance = 0.03f;
        public float PressedDistance = 0.015f;
        public float MinPressedDistance = 0.0075f;
        public float ReleaseOffset = 0.0075f;
        public float InitiatedDistanceBlendFactor = 0.2f;
        public float PressedDistanceBlendFactor = 0.3f;
        public float DistanceVelocityThreshold = 0.01f;
        public float TipFactor = 0.8f; // the tip is right at the end, so we need to back off a bit to account for the radius. TODO: compute this from PressDistance
        public float ConfidenceThreshold = 0.65f;

        public FingerPinchDetector[] PinchDetectors;
        public int PinchPriority = 0;

        protected override void Awake()
        {
            base.Awake();
            PinchDetectors = new FingerPinchDetector[4];
            for (int i = 0; i < 4; ++i)
            {
                var pd = new FingerPinchDetector(DistanceFilter, DistanceVelocityFilterCutoff);
                pd.InitiatedDistance = InitiatedDistance;
                pd.MinInitiatedDistance = MinInitiatedDistance;
                pd.PressedDistance = PressedDistance;
                pd.MinPressedDistance = MinPressedDistance;
                pd.ReleaseOffset = ReleaseOffset;
                pd.InitiatedDistanceBlendFactor = InitiatedDistanceBlendFactor;
                pd.PressedDistanceBlendFactor = PressedDistanceBlendFactor;
                pd.DistanceVelocityThreshold = DistanceVelocityThreshold;
                pd.ConfidenceThreshold = ConfidenceThreshold;

                PinchDetectors[i] = pd;
            }
        }

        public float GetPinchStrength(Digit finger)
        {
            if (finger == Digit.Thumb) return 0f;
            return PinchDetectors[(int)finger - 1].Strength;
        }

        public float GetPinchConfidence(Digit finger)
        {
            return PinchDetectors[(int)finger - 1].Confidence;
        }

        public int GetDetectorPriority()
        {
            return PinchPriority;
        }

        void Update()
        {
            var thumb = Hand.Thumb;
            for (int i = 0; i < 4; ++i)
            {
                var pd = PinchDetectors[i];

                var finger = Hand.GetFinger(Digit.Index + i);
                pd.Confidence = Mathf.Lerp(HMLUConfidence(Hand.Confidence, false), Mathf.Lerp(HMLUConfidence(thumb.Confidence, true), HMLUConfidence(finger.Confidence, true), 0.66f), 0.33f);
                pd.Update((Vector3.Lerp(thumb.Distal.position, thumb.Tip.position, TipFactor), thumb.Distal.position),
                          (Vector3.Lerp(finger.Distal.position, finger.Tip.position, TipFactor), finger.Distal.position), Time.deltaTime);
            }
        }

        float HMLUConfidence(float confidence, bool finger)
        {
            return confidence >= 0.85f ? 1.0f  : // HIGH
                   confidence >= 0.7f  ? 0.75f : // MED
                   confidence > 0.01f  ? 0.5f  : // LOW
                   finger              ? 0.5f  : // fingers don't have not tracked, same as LOW
                                         0.0f;   // not tracked
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandSkeletonPinchDetector))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandSkeletonPinchDetector> { }
#endif
    }
}

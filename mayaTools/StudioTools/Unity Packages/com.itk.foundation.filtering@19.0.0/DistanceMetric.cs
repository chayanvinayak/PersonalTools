using System;
using UnityEngine;

namespace ITK
{
    public class DistanceMetric
    {
        public Transform Start;
        public Transform End;
        public Vector3 StartPosition { get; set; } // will be updated if Start is set
        public Vector3 EndPosition { get; set; } // will be updated if End is set

        public float FocusStartBias = 0.5f;
        public float ActivationThreshold = 0.5f;
        public float DeactivationThreshold = 0.55f;
        public float PressedThreshold = 0.2f;
        public float ReleasedThreshold = 0.25f;

        private Filter<float> DistanceFilter;
        public Func<Filter<float>> CreateDistanceFilter { get; set; }

        public Vector3 Focus
        {
            get
            {
                return Vector3.Lerp(StartPosition, EndPosition, FocusStartBias);
            }
        }

        public float FilteredDistance { get; private set; }

        public float Distance
        {
            get
            {
                return Vector3.Distance(StartPosition, EndPosition);
            }
        }

        public float Strength
        {
            get
            {
                return Mathf.InverseLerp(ActivationThreshold, IsPressed ? ReleasedThreshold : PressedThreshold, Distance);
            }
        }

        public float FilteredStrength
        {
            get
            {
                return Mathf.InverseLerp(ActivationThreshold, IsPressed ? ReleasedThreshold : PressedThreshold, Mathf.Min(FilteredDistance, Distance));
            }
        }

        public bool IsActive { get; private set; }
        public bool IsPressed { get; private set; }

        public void Update()
        {
            if (Start != null) StartPosition = Start.position;
            if (End != null) EndPosition = End.position;
            if (DistanceFilter == null && CreateDistanceFilter != null)
            {
                DistanceFilter = CreateDistanceFilter();
            }
            FilteredDistance = DistanceFilter == null ? Distance : DistanceFilter(Distance, Time.deltaTime);
            IsPressed = Mathf.Approximately(FilteredStrength, 1.0f);
            IsActive = !Mathf.Approximately(FilteredStrength, 0.0f);
        }
    }
}

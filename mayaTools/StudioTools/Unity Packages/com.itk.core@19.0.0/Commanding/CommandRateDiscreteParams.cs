using UnityEngine;
using System;

namespace ITK
{
    [CreateAssetMenu(fileName = "Discrete", menuName = "ITK/Commanding/RateLimiters/Discrete")]
    public class CommandRateDiscreteParams : ScriptableObject
    {
        [Flags]
        public enum EventTime { None = 0, Start = 1, End = 2, Cancel = 4 };

        [EnumFlag]
        public EventTime ValidTime;
    }
}

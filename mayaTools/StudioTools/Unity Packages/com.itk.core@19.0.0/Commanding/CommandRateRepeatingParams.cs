using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "Repeating", menuName = "ITK/Commanding/RateLimiters/Repeating")]
    public class CommandRateRepeatingParams : ScriptableObject
    {
        [Tooltip("Delay between the initial actuation and the repeating interval")]
        public float Delay;
        public float RepeatInterval;
        [Tooltip("Should we update the handler when the input is de-activated")]
        public bool SendOnEnd = false;
    }
}

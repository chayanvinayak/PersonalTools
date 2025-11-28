using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "OneRupee", menuName = "ITK/Filters/OneRupee")]
    public class OneRupeeParameters : ScriptableObject, IFilterParameters
    {
        public AnimationCurve SpeedToCutoffFrequency = AnimationCurve.Linear(0, 0, 100, 100);
        public float VelocityCutoffFrequency = 1f;
        public float CutoffCutoffFrequency = 0.3f;
    }
}

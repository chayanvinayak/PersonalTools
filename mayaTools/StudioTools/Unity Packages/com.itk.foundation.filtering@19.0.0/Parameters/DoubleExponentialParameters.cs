using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "DoubleExponential", menuName = "ITK/Filters/DoubleExponential")]
    public class DoubleExponentialParameters : ScriptableObject, IFilterParameters { public float CutoffFrequency = 1f, VelocityCutoffFrequency = 1f, VelocityFactor = 1f; }
}

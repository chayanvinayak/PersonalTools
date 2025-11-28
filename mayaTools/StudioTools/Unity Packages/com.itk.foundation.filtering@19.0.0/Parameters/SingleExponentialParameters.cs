using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "SingleExponential", menuName = "ITK/Filters/SingleExponential")]
    public class SingleExponentialParameters : ScriptableObject, IFilterParameters { public float CutoffFrequency = 1f; }
}

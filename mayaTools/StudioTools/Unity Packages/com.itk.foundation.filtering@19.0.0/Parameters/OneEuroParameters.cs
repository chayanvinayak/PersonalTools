using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "OneEuro", menuName = "ITK/Filters/OneEuro")]
    public class OneEuroParameters : ScriptableObject, IFilterParameters { public float CutoffFrequency = 1f, VelocityCutoffFrequency = 1f, SpeedRelaxStrength = 1f; }
}

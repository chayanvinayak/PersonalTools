using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "Pid", menuName = "ITK/Filters/Pid")]
    public class PidParameters : ScriptableObject, IFilterParameters { public float Pgain = 1f, Igain = 0f, Dgain = 0f; }
}

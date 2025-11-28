using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "Normalize", menuName = "ITK/Commanding/ArgProcessor/Normalize")]
    public class NormalizeArgsParams : ScriptableObject
    {
        public float MinValue;
        public float MaxValue;
        [Tooltip("If true, args are nomalized to [0, 1]. Otherwise, mapped to [-1, 1]")]
        public bool ZeroBased;
    }
}

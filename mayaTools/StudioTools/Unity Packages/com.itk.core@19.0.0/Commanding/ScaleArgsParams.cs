using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    [CreateAssetMenu(fileName = "Scale", menuName = "ITK/Commanding/ArgProcessor/Scale")]
    public class ScaleArgsParams : ScriptableObject
    {
        public float ScaleAmount;
    }
}

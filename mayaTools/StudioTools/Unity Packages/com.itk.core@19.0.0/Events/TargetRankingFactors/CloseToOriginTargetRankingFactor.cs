using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Target Ranking Factor that favors elements close to manipulator's origin.",
               "This component only has effect when applied to the InputRouter. All ranking factors on the InputRouter will be used to score which element a manipulator is targeting.")]
    public class CloseToOriginTargetRankingFactor : TargetRankingFactor
    {
        [Tooltip("Score formula: Clamp01( 1 - distance * DistanceScalar )")]
        public float DistanceScalar = 0.25f;

        protected override float Rank (TargetRankingData manipulatorData)
        {
            // prefer closer to origin
            return Mathf.Clamp01(1f - manipulatorData.Hit.distance * DistanceScalar);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(CloseToOriginTargetRankingFactor))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<CloseToOriginTargetRankingFactor> { }
#endif
    }
}

using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Target Ranking Factor that favors elements with shorter projected distance to the primary ray.",
           "This component only has effect when applied to the InputRouter. All ranking factors on the InputRouter will be used to score which element a manipulator is targeting.")]
    public class CloseToPrimaryTargetRankingFactor : TargetRankingFactor
    {
        [Tooltip("Score formula: Clamp01( 1 - projectedDistanceFromPrimaryRay * DistanceScalar )")]
        public float DistanceScalar = 0.5f;

        protected override float Rank (TargetRankingData manipulatorData)
        {
            // prefer closer to primary
            return Mathf.Clamp01(1f - manipulatorData.Hit.distanceFromPrimaryRay * DistanceScalar);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(CloseToPrimaryTargetRankingFactor))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<CloseToPrimaryTargetRankingFactor> { }
#endif
    }
}

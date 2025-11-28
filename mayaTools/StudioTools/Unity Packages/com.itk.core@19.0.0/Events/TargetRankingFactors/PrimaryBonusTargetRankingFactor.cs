using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Target Ranking Factor that boosts the score of any element hit by the primary ray.",
               "This component only has effect when applied to the InputRouter. All ranking factors on the InputRouter will be used to score which element a manipulator is targeting.")]
    public class PrimaryBonusTargetRankingFactor : TargetRankingFactor
    {
        [Tooltip("Score boost for being hit by the primary ray.")]
        public float BonusScore = 0.1f;

        protected override float Rank (TargetRankingData manipulatorData)
        {
            // slight bump for primary
            return manipulatorData.Hit.fromPrimary ? BonusScore : 0.0f;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(PrimaryBonusTargetRankingFactor))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<PrimaryBonusTargetRankingFactor> { }
#endif
    }
}

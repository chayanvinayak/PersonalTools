using UnityEngine;

namespace ITK
{
    public interface ITargetRankingFactor
    {
        float GetTargetRankingScore(TargetRankingData rankingData);
    }

    public class TargetRankingData
    {
        public CustomHit Hit;
        public Element Element;
        public float Area;
    }

    public class TargetRankingFactor : DependBehavior, ITargetRankingFactor
    {
        [Tooltip("The overall weight / influence of this factor.  Set to one to fully enable, and zero to disable this factor.")]
        public float Weight = 1f;

        public virtual float GetTargetRankingScore(TargetRankingData rankingData)
        {
            return Rank(rankingData) * Weight;
        }

        protected virtual float Rank (TargetRankingData manipulatorData) { return 0f; }
    }
}

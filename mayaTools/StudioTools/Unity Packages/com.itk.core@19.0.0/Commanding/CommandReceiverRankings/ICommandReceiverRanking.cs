using UnityEngine;

namespace ITK
{
    public interface ICommandReceiverRanking
    {
        void PreRankingSetup();
        float GetRankingScore(PotentialCommandReceiver receiver);
        void PostRankingCleanup();
    } 

    public abstract class CommandReceiverRanking : DependBehavior, ICommandReceiverRanking
    {
        public virtual void PreRankingSetup() { }

        public virtual float GetRankingScore(PotentialCommandReceiver receiver)
        {
            return Rank(receiver);
        }

        public virtual void PostRankingCleanup() { }

        public virtual float Rank(PotentialCommandReceiver receiver) { return receiver.Weight; }
    }
}

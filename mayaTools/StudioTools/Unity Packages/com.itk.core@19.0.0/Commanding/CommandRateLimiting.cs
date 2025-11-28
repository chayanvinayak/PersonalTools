using UnityEngine;
using System;

namespace ITK
{
    public enum CommandRateLimiterType
    {
        NoLimit,
        Repeating,
        Discrete
    }

    [Serializable]
    public class CommandRateLimiterParams
    {
        public CommandRateLimiterType LimiterType = CommandRateLimiterType.NoLimit;

        [ExtendedScriptableObject]
        public CommandRateRepeatingParams RepeatingParams;

        [ExtendedScriptableObject]
        public CommandRateDiscreteParams DiscreteParams;

        public ICommandRateLimiter CreateLimiter()
        {
            switch (LimiterType)
            {
                case CommandRateLimiterType.NoLimit:
                    return new PassthroughLimiter();
                case CommandRateLimiterType.Repeating:
                    if (RepeatingParams)
                        return new RepeatingLimiter(RepeatingParams);
                    break;
                case CommandRateLimiterType.Discrete:
                    if (DiscreteParams)
                        return new DiscreteLimiter(DiscreteParams);
                    break;
            }
            Debug.LogWarning($"CommandRateLimiter of type {LimiterType} is missing params, defaulting to Passthrough");
            return new PassthroughLimiter();
        }
    }

    public interface ICommandRateLimiter
    {
        bool ShouldSend(CommandArgs args);
    }

    public class PassthroughLimiter : ICommandRateLimiter
    {
        public bool ShouldSend(CommandArgs args) => true;
    }

    public class RepeatingLimiter : ICommandRateLimiter
    {
        private CommandRateRepeatingParams Params;

        public RepeatingLimiter(CommandRateRepeatingParams repeatParams)
        {
            Params = repeatParams;
            NextUpdateTime = Params.Delay;
        }

        float CommandTime = 0f;
        float NextUpdateTime = 0f;

        public bool ShouldSend(CommandArgs args)
        {
            if (args.Phase == CommandLifetimePhase.End)
                return Params.SendOnEnd;

            if (args.Phase != CommandLifetimePhase.Update)
                return true;
            
            CommandTime += Time.deltaTime;
            if (CommandTime > NextUpdateTime)
            {
                NextUpdateTime += Params.RepeatInterval;
                return true;
            }
            return false;
        }
    }

    public class DiscreteLimiter : ICommandRateLimiter
    {
        private CommandRateDiscreteParams Params;

        public DiscreteLimiter(CommandRateDiscreteParams discreteParams)
        {
            Params = discreteParams;
        }

        public bool ShouldSend(CommandArgs args)
        {
            switch(args.Phase)
            {
                case CommandLifetimePhase.Begin:
                    return (Params.ValidTime & CommandRateDiscreteParams.EventTime.Start) > 0;
                case CommandLifetimePhase.End:
                    return (Params.ValidTime & CommandRateDiscreteParams.EventTime.End) > 0;
                case CommandLifetimePhase.Cancel:
                    return (Params.ValidTime & CommandRateDiscreteParams.EventTime.Cancel) > 0;
            }
            return false;
        }
    }
}

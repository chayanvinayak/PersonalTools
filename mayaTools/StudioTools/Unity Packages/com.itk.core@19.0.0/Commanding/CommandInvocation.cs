using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    public class CommandInvocation
    {
        ICommandHandler Receiver = null;
        ICommandArgAdapter Adapter = null;
        ICommandArgProcessor Processor = null;
        ICommandRateLimiter Limiter = null;

        public bool IsBound => Receiver != null;
        public bool IsBoundTo(ICommandHandler handler) => Receiver == handler;

        public void BindTo(ICommandHandler receiver, CommandBinding.CommandInfo commandInfo)
        {
            Adapter = commandInfo.AdapterParams.CreateAdapter();
            Adapter.Init(commandInfo.Command);
            Processor = commandInfo.ProcessorParams.CreateProcessor();
            Limiter = commandInfo.LimiterParams.CreateLimiter();
            Receiver = receiver;            
        }

        public void DispatchCommandArgs(CommandArgs args)
        {
            switch(args.Phase)
            {
                case CommandLifetimePhase.Begin:
                    CommandBegin(args);
                    break;
                case CommandLifetimePhase.Update:
                    CommandUpdate(args);
                    break;
                case CommandLifetimePhase.End:
                    CommandEnd(args);
                    break;
                case CommandLifetimePhase.Cancel:
                    CommandCancel(args);
                    break;
                case CommandLifetimePhase.Instant:
                    CommandInstant(args);
                    break;
                default:
                    throw new System.NotImplementedException($"Trying to dispatch unhandled command phase '{args.Phase}'");
            }
        }

        protected void TrySend(CommandArgs args)
        {
            var finalArgs = Processor.ModifyArgs(Adapter.Transform(args));
            if (Limiter.ShouldSend(finalArgs))
            {
                Receiver?.OnCommand(finalArgs);
                args.InputCaptured = finalArgs.InputCaptured; //args might be a different object than finalArgs, if there's a type adapter.
            }
        }

        protected void CommandBegin(CommandArgs args)
        {
            TrySend(args);
        }

        protected void CommandUpdate(CommandArgs args)
        {
            TrySend(args);
        }

        protected void CommandEnd(CommandArgs args)
        {
            TrySend(args);

            Reset();
        }

        protected void CommandCancel(CommandArgs args)
        {
            TrySend(args);

            Reset();
        }

        protected void CommandInstant(CommandArgs args)
        {
            TrySend(args);

            Reset();
        }

        protected void Reset()
        {
            Receiver = null;
            Adapter = null;
            Processor = null;
            Limiter = null;
        }
    }
}

using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System;

namespace ITK
{
    public class CommandInputProcessor
    {
        private CommandArgs InputArgs;
        private CommandManager CommandManager;
        private CommandBinding Binding;
        private CommandInvocation Invocation;

        public enum CommandState { Inactive, Active, Cancelled };
        public CommandState State = CommandState.Inactive;

        public CommandInputProcessor(CommandManager commandManager, CommandBinding binding)
        {
            Binding = binding;
            CommandManager = commandManager;
            Invocation = new CommandInvocation();
        }

        private (PotentialCommandReceiver receiver, ICommandHandler handler) GetCommandHandler()
        {
            var receiver = CommandManager.FindReceiver(Binding);
            if (receiver == null)
                return (null, null);

            var handler = receiver.ReceivingElement.GetComponent<ICommandHandler>();
            return (receiver, handler);
        }

        protected bool CheckForReceiver<T>() where T : CommandArgs, new()
        {
            if (State == CommandState.Cancelled)
                return false;

            if (!Invocation.IsBound)
            {
                (PotentialCommandReceiver receiver, ICommandHandler handler) = GetCommandHandler();
                if (receiver == null || handler == null)
                    return false;

                var commandInfo = Binding.Commands.Find((item) => item.Command == receiver.Command);
                InputArgs = new T
                {
                    Command = commandInfo.Command,
                    Phase = CommandLifetimePhase.Begin
                };
                BindCommand(handler, commandInfo);
            }
            else
            {
                if (!InputArgs.InputCaptured)
                {
                    (PotentialCommandReceiver receiver, ICommandHandler handler) = GetCommandHandler();
                    if (receiver == null || !Invocation.IsBoundTo(handler))
                    {
                        CancelCommand();
                        return false;
                    }
                }
                InputArgs.Phase = CommandLifetimePhase.Update;
            }
            return true;
        }

        public void GotFloatData(float data, CommandLifetimePhase phaseHint = CommandLifetimePhase.Unknown)
        {
            if (CheckForReceiver<FloatCommandArgs>())
            {
                (InputArgs as FloatCommandArgs).Data = data;
                if (phaseHint != CommandLifetimePhase.Unknown)
                    InputArgs.Phase = phaseHint;
                Invocation.DispatchCommandArgs(InputArgs);
            }
            CheckCommandDeactivation(phaseHint);
        }

        public void GotVec2(Vector2 data, CommandLifetimePhase phaseHint = CommandLifetimePhase.Unknown)
        {
            if (CheckForReceiver<Vec2CommandArgs>())
            {
                (InputArgs as Vec2CommandArgs).Data = data;
                if (phaseHint != CommandLifetimePhase.Unknown)
                    InputArgs.Phase = phaseHint;
                Invocation.DispatchCommandArgs(InputArgs);
            }
            CheckCommandDeactivation(phaseHint);
        }

        public void GotVoid(CommandLifetimePhase phaseHint = CommandLifetimePhase.Unknown)
        {
            if (CheckForReceiver<CommandArgs>())
            {
                if (phaseHint != CommandLifetimePhase.Unknown)
                    InputArgs.Phase = phaseHint;
                Invocation.DispatchCommandArgs(InputArgs);
            }
            CheckCommandDeactivation(phaseHint);
        }

        private void CheckCommandDeactivation(CommandLifetimePhase phase)
        {
            if (phase == CommandLifetimePhase.End || phase == CommandLifetimePhase.Cancel)
                State = CommandState.Inactive;
        }

        private void BindCommand(ICommandHandler handler, CommandBinding.CommandInfo commandInfo)
        {
            Invocation.BindTo(handler, commandInfo);
            State = CommandState.Active;
        }

        private void CancelCommand()
        {
            InputArgs.Phase = CommandLifetimePhase.Cancel;
            Invocation.DispatchCommandArgs(InputArgs);
            State = CommandState.Cancelled;
        }
    }
}

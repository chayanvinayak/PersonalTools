using System;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("A list of Command/Weigth pairs, raised to the CommandManager by command producers", 
        "When a CommandBinding is raised, the CommandManager figures out which Command is the most appropriate in the current context.")]
    public class CommandBinding : ScriptableObject
    {
        public enum ControlInputType { Void, Float, Vec2, Unspecified };
        public ControlInputType InputType = ControlInputType.Unspecified;

        [Serializable]
        public struct CommandInfo
        {
            public ITKCommand Command;
            public CommandArgAdapterParams AdapterParams;
            public CommandArgProcessorParams ProcessorParams;
            public CommandRateLimiterParams LimiterParams;
            public float Weight;
        }
        public List<CommandInfo> Commands;

        //At editor time, try to validate the types involved to streamline UI.
        public void ValidateBinding()
        {
            if (Commands == null)
                return;

            string warningMsg = string.Empty;
            foreach (var info in Commands)
            {
                if (info.Command == null)
                    continue;

                if (info.Command.GetType() == typeof(ITKCommand))
                {
                    info.AdapterParams.AdapterType = CommandArgAdapterType.ToVoid;
                }
                else if (info.Command is FloatCommand fCommand)
                {
                    if (InputType == ControlInputType.Float)
                        info.AdapterParams.AdapterType = CommandArgAdapterType.Identity;
                    else if (InputType == ControlInputType.Vec2)
                        info.AdapterParams.AdapterType = CommandArgAdapterType.Vec2ToFloat;
                    else if (InputType != ControlInputType.Unspecified)
                        warningMsg += $"Command '{info.Command.name}' is a Float command, bound to unsupported input type {InputType}\n";
                }
                else if (info.Command is Vec2Command v2Command)
                {
                    if (InputType == ControlInputType.Vec2)
                        info.AdapterParams.AdapterType = CommandArgAdapterType.Identity;
                    else if (InputType != ControlInputType.Unspecified)
                        warningMsg += $"Command '{info.Command.name}' is a Vec2 command, bound to unsupported input type {InputType}\n";
                }
            }

            if (warningMsg.Length > 0)
            {
                warningMsg = "Type mismatch detected in binding, falling back to unspecified InputType: \n" + warningMsg;
                Debug.LogWarning(warningMsg);
                InputType = ControlInputType.Unspecified;
            }
        }
    }
}

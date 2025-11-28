using UnityEngine;
using System;

namespace ITK
{
    public enum CommandArgAdapterType
    {
        Identity,
        ToVoid,
        Vec2ToFloat
    }

    [Serializable]
    public class CommandArgAdapterParams
    {
        public CommandArgAdapterType AdapterType = CommandArgAdapterType.Identity;

        [ExtendedScriptableObject]
        public Vec2ToFloatParams Vec2ToFloatParams;

        public ICommandArgAdapter CreateAdapter()
        {
            switch (AdapterType)
            {
                case CommandArgAdapterType.ToVoid:
                    return new AdaptToVoid();
                case CommandArgAdapterType.Vec2ToFloat:
                    if (Vec2ToFloatParams)
                        return new AdaptVec2ToFloat(Vec2ToFloatParams);
                    break;
                case CommandArgAdapterType.Identity:
                    return new IdentityAdapter();
            }
            Debug.LogWarning($"CommandArgAdapter of type {AdapterType} is missing params, defaulting to Identity");
            return new IdentityAdapter();
        }
    }


    public interface ICommandArgAdapter
    {
        public void Init(ITKCommand command);
        public CommandArgs Transform(CommandArgs data);
    }

    public class IdentityAdapter : ICommandArgAdapter
    {
        public void Init(ITKCommand command) { }
        public CommandArgs Transform(CommandArgs data) => data;
    }

    public class AdaptToVoid : ICommandArgAdapter
    {
        private CommandArgs Args = new CommandArgs();

        public void Init(ITKCommand command)
        {
            Args.Command = command;
        }

        public CommandArgs Transform(CommandArgs data)
        {
            Args.CopyFrom(data);
            return Args;
        }
    }

    public class AdaptVec2ToFloat : ICommandArgAdapter
    {
        private FloatCommandArgs Args;
        private Vec2ToFloatParams Params;

        public AdaptVec2ToFloat(Vec2ToFloatParams floatParams)
        {
            Args = new FloatCommandArgs();
            Params = floatParams;
        }

        public void Init(ITKCommand command)
        {
            Args.Command = command;
        }

        public CommandArgs Transform(CommandArgs data)
        {
            var v2Data = data as Vec2CommandArgs;
            Args.Data = Params.ComponentToUse == Vec2ToFloatParams.Component.X ? v2Data.Data.x : v2Data.Data.y;
            Args.CopyFrom(data);
            return Args;
        }
    }
}

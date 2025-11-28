using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System;

namespace ITK
{
    
    public enum CommandArgProcessorType
    {
        None,
        Scale,
        Normalize,
    }

    [Serializable]
    public class CommandArgProcessorParams
    {
        public CommandArgProcessorType ProcessorType = CommandArgProcessorType.None;

        [ExtendedScriptableObject]
        public ScaleArgsParams ScaleParams;
        [ExtendedScriptableObject]
        public NormalizeArgsParams NormalizeParams;

        public ICommandArgProcessor CreateProcessor()
        {
            switch(ProcessorType)
            {
                case CommandArgProcessorType.Scale:
                    if (ScaleParams)
                        return new ScaleArgs(ScaleParams);
                    break;
                case CommandArgProcessorType.Normalize:
                    if (NormalizeParams)
                        return new NormalizeArgs(NormalizeParams);
                    break;
                case CommandArgProcessorType.None:
                    return new PassthroughArgs();
            }
            Debug.LogWarning($"CommandArgProcessor of type {ProcessorType} is missing params, defaulting to Passthrough");
            return new PassthroughArgs();
        }
    }

    public interface ICommandArgProcessor
    {
        CommandArgs ModifyArgs(CommandArgs a);
    }

    public class PassthroughArgs : ICommandArgProcessor
    {
        public CommandArgs ModifyArgs(CommandArgs a) => a;
    }

    public class ScaleArgs : ICommandArgProcessor, ICommandArgVisitor
    {
        private ScaleArgsParams Params;

        public ScaleArgs(ScaleArgsParams p)
        {
            Params = p;
        }

        public CommandArgs ModifyArgs(CommandArgs a)
        {
            a.Accept(this);
            return a;
        }

        public void Visit(CommandArgs a) {}
        public void Visit(FloatCommandArgs a) => a.Data *= Params.ScaleAmount;
        public void Visit(Vec2CommandArgs a) => a.Data *= Params.ScaleAmount;
    }

    public class NormalizeArgs : ICommandArgProcessor, ICommandArgVisitor
    {
        private NormalizeArgsParams Params;

        public NormalizeArgs(NormalizeArgsParams p)
        {
            Params = p;
        }

        public CommandArgs ModifyArgs(CommandArgs a)
        {
            a.Accept(this);
            return a;
        }

        private float ILerp(float value)
        {
            value = Mathf.Clamp(value, Params.MinValue, Params.MaxValue);
            float t = Mathf.InverseLerp(Params.MinValue, Params.MaxValue, value);
            if (Params.ZeroBased)
                return t;
            else
                return t*2 - 1f;
        }

        private Vector2 ILerp(Vector2 value)
        {
            return new Vector2(ILerp(value.x), ILerp(value.y));
        }

        public void Visit(CommandArgs a) { }
        public void Visit(FloatCommandArgs a) => a.Data = ILerp(a.Data);
        public void Visit(Vec2CommandArgs a) => a.Data = ILerp(a.Data);
    }
}

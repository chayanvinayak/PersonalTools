using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    public interface ICommandReceiverFinder
    {
        IEnumerable<PotentialCommandReceiver> GetPotentialReceivers(CommandBinding validCommands);
    }

    public class PotentialCommandReceiver : IEqualityComparer<PotentialCommandReceiver>
    {
        public Element ReceivingElement { get; private set; }
        public ITKCommand Command { get; private set; }

        public float Weight;

        public PotentialCommandReceiver(Element r, ITKCommand c, float w)
        {
            ReceivingElement = r;
            Command = c;
            Weight = w;
        }

        public PotentialCommandReceiver(Element r, ITKCommand c)
        {
            ReceivingElement = r;
            Command = c;
            Weight = 1f;
        }

        public bool Equals(PotentialCommandReceiver x, PotentialCommandReceiver y)
        {
            if (x == null)
                return y == null;
            if (y == null)
                return x == null;

            return x.ReceivingElement == y.ReceivingElement && x.Command == y.Command;
        }

        public int GetHashCode(PotentialCommandReceiver obj)
        {
            int rHash = obj.ReceivingElement.GetHashCode();
            int cHash = obj.Command.GetHashCode();

            return rHash ^ cHash;
        }

        public override bool Equals(object obj)
        {
            return Equals(this, (PotentialCommandReceiver)obj);
        }

        public override int GetHashCode()
        {
            return GetHashCode(this);
        }
    }
}
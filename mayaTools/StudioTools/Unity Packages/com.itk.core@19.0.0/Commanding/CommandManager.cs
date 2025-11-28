using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using System;

namespace ITK
{
    [InspectorHelp("Responsible for receiving commands and routing them to the appropriate handlers",
                   "CommandManager uses ReceiverFinders to find eligible command receivers, and Rankers to find the best potential receiver")]
    public class CommandManager : DependBehavior
    {
        //TODO temporary hack until I find a better way to do this
        [Depend(Flags = DependFlags.Scene)]
        public Manipulator CommandManipulator;

        [Group(InspectorGroups.Debugging)]
        [Depend(Flags = DependFlags.Scene | DependFlags.Optional)] public DebugVisualizer DebugVisualizer;
        [Depend(Flags = DependFlags.Scene)] public HeadSkeleton HeadSkeleton;
        public enum DebugVisualizerFlags
        {
            None = 0,
            AllReceiverText = 1 << 1,
            BestReceiverText = 1 << 2,
            BestReceiver = 1 << 3
        }
        [EnumFlag] [Group(InspectorGroups.Debugging)] public DebugVisualizerFlags DebugVisualization;
        [Group(InspectorGroups.Debugging)] public Color BestReceiverColor;

        private CachedComponentList<ICommandReceiverFinder> CommandReceiverFinders = new CachedComponentList<ICommandReceiverFinder>();
        private CachedComponentList<ICommandReceiverRanking> CommandReceiverRankings = new CachedComponentList<ICommandReceiverRanking>();

        private HashSet<PotentialCommandReceiver> PotentialReceivers = new HashSet<PotentialCommandReceiver>();

        protected override void Start()
        {
            base.Start();
            CommandReceiverFinders.Refresh(this);
            CommandReceiverRankings.Refresh(this);
        }

        public PotentialCommandReceiver FindReceiver(CommandBinding commandSet)
        {
            if (commandSet == null)
                return null;

            GatherValidReceivers(commandSet);
            var bestReceiver = FindBestReceiver();

            if (bestReceiver != null)
            {
                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.BestReceiver) > 0 && bestReceiver.ReceivingElement.HitCollider)
                    DebugVisualizer.NotifyLine(HeadSkeleton.CenterEye.position, bestReceiver.ReceivingElement.HitCollider.bounds.center, BestReceiverColor, 5f);
                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.BestReceiverText) > 0)
                    DebugVisualizer.NotifyText("Command " + bestReceiver.Command.name + " will be sent to " + bestReceiver.ReceivingElement.name, Color.green);

                return bestReceiver;
            }
            return null;
        }

        private void GatherValidReceivers(CommandBinding commandSet)
        {
            PotentialReceivers.Clear();
            foreach (var finder in CommandReceiverFinders)
            {
                var receivers = finder.GetPotentialReceivers(commandSet);
                foreach (var receiver in receivers)
                    PotentialReceivers.Add(receiver);
            }

            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.AllReceiverText) > 0)
            {
                foreach (var receiver in PotentialReceivers)
                {
                    DebugVisualizer.NotifyText("Possible Receiver: Command " + receiver.Command.name + " to " + receiver.ReceivingElement.name);
                }
            }
        }

        private PotentialCommandReceiver FindBestReceiver()
        {
            PotentialCommandReceiver bestReceiver = null;
            if (PotentialReceivers.Count == 0)
                return bestReceiver;

            foreach (var ranking in CommandReceiverRankings)
                ranking.PreRankingSetup();

            //A receiver needs to get a ranking score > 0 to be valid.
            float bestScore = 0f;
            foreach (var target in PotentialReceivers)
            {
                float score = 0f;
                foreach (var ranking in CommandReceiverRankings)
                {
                    score += ranking.GetRankingScore(target);
                }

                if (score > bestScore)
                {
                    bestScore = score;
                    bestReceiver = target;
                }
            }

            foreach (var ranking in CommandReceiverRankings)
                ranking.PostRankingCleanup();

            return bestReceiver;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(CommandManager))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<CommandManager> { }
#endif
    }
}

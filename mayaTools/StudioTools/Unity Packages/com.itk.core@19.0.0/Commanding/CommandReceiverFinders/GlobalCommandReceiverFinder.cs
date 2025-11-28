using System.Collections.Generic;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("A way to manually specify command handlers that are always valid.",
   "Any handler in the list of global handlers will be considered valid if can handle a command. (May still be given a score of 0 and not fire)")]
    public class GlobalCommandReceiverFinder : DependBehavior, ICommandReceiverFinder
    {
        public List<Element> GlobalHandlers = new List<Element>();

        private List<PotentialCommandReceiver> PotentialReceivers = new List<PotentialCommandReceiver>();
        IEnumerable<PotentialCommandReceiver> ICommandReceiverFinder.GetPotentialReceivers(CommandBinding validCommands)
        {
            PotentialReceivers.Clear();
            if (!isActiveAndEnabled)
                return PotentialReceivers;

            foreach (var handler in GlobalHandlers)
            {
                foreach (var commandInfo in validCommands.Commands)
                {
                    if (handler.CanHandleCommand(commandInfo.Command))
                        PotentialReceivers.Add(new PotentialCommandReceiver(handler, commandInfo.Command, commandInfo.Weight));
                }
            }
            return PotentialReceivers;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(GlobalCommandReceiverFinder))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<GlobalCommandReceiverFinder> { }

#endif
    }
}

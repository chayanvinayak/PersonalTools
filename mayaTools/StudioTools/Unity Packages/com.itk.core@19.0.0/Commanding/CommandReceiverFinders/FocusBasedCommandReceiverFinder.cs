using System.Collections.Generic;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("Finds potential command receivers based on the current focus element.",
       "Anything in the current focus element's ancestor tree is considered a potential receiver.")]
    public class FocusBasedCommandReceiverFinder : DependBehavior, ICommandReceiverFinder
    {
        [Depend] public FocusManager FocusManager;
        [Depend] public InputRouter InputRouter;

        private List<PotentialCommandReceiver> Receivers = new List<PotentialCommandReceiver>();

        public IEnumerable<PotentialCommandReceiver> GetPotentialReceivers(CommandBinding validCommands)
        {
            Receivers.Clear();
            if (!isActiveAndEnabled || FocusManager.FocusElement == null)
                return Receivers;

            var route = InputRouter.GetBubbleRoute(FocusManager.FocusElement);
            foreach (var element in route)
            {
                var clipModel = element.GetComponent<ClipModel>();
                if (clipModel && clipModel.IsFullyClipped)
                    continue;

                foreach (var commandInfo in validCommands.Commands)
                {
                    if (element.CanHandleCommand(commandInfo.Command))
                    {
                        Receivers.Add(new PotentialCommandReceiver(element, commandInfo.Command, commandInfo.Weight));
                    }
                }
            }
            return Receivers;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(FocusBasedCommandReceiverFinder))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FocusBasedCommandReceiverFinder> { }

#endif
    }
}

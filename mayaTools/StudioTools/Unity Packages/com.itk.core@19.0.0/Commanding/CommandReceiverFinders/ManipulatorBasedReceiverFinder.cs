using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("Finds potential command receivers based on active manipulators.",
       "Can be set to consider elements targetted by a manipulator, or elements in the hierarchy of the target element.")]
    public class ManipulatorBasedReceiverFinder : DependBehavior, ICommandReceiverFinder
    {
        [Depend(Flags = DependFlags.Scene)] public DeviceManager DeviceManager;
        [Depend(Flags = DependFlags.Scene)] public InputRouter InputRouter;

        [EnumFlag]
        public ManipulatorTags ManipulatorsToIgnore = ManipulatorTags.Gaze;

        public enum ManipulatorOverlap 
        {
            TargetOnly,
            TargetHierarchy
        };

        public ManipulatorOverlap ValidElements = ManipulatorOverlap.TargetHierarchy;

        private List<PotentialCommandReceiver> Receivers = new List<PotentialCommandReceiver>();
        private List<Manipulator> ActiveManipulators = new List<Manipulator>();
        [HideInInspector] public Dictionary<Element, CommandingManipulatorHitInfo> ElementHitInfo = new Dictionary<Element, CommandingManipulatorHitInfo>();

        public IEnumerable<PotentialCommandReceiver> GetPotentialReceivers(CommandBinding validCommands)
        {
            ActiveManipulators.Clear();
            Receivers.Clear();
            ElementHitInfo.Clear();
            if (!isActiveAndEnabled)
                return Receivers;

            GatherReceivers(validCommands);
            return Receivers;
        }

        private void GatherReceivers(CommandBinding validCommands)
        {
            foreach (var driver in DeviceManager.Drivers)
            {
                foreach (var device in driver.Devices)
                {
                    foreach (var manipulator in device.Manipulators)
                    {
                        if (!manipulator.IsActive)
                            continue;

                        if ((ManipulatorsToIgnore & manipulator.Tags) == 0)
                            ActiveManipulators.Add(manipulator);
                    }
                }
            }

            foreach (var manipulator in ActiveManipulators)
            {
                if (manipulator.TargetElement != null)
                {
                    if (ValidElements == ManipulatorOverlap.TargetOnly)
                    {
                        TryAddReceivers(manipulator.TargetElement, validCommands, manipulator, ManipulatorOverlap.TargetOnly, 0);
                    }
                    else
                    {
                        var route = InputRouter.GetBubbleRoute(manipulator.TargetElement);
                        for (int i = 0; i < route.Length; ++i)
                        {
                            var item = route[i];
                            TryAddReceivers(item, validCommands, manipulator, ManipulatorOverlap.TargetHierarchy, i);
                        }
                    }
                }
            }
        }

        private void TryAddReceivers(Element element, CommandBinding validCommands, Manipulator manipulator, ManipulatorOverlap overlap, int depth)
        {
            //Multiple manipulators may be active, but no need to add duplicate element/command pairs.
            bool addReceiver = !ElementHitInfo.ContainsKey(element);
            bool updateManipulator = !addReceiver;
            if (addReceiver)
            {
                foreach (var info in validCommands.Commands)
                {
                    if (element.CanHandleCommand(info.Command))
                    {
                        Receivers.Add(new PotentialCommandReceiver(element, info.Command, info.Weight));
                        updateManipulator = true;
                    }
                }
            }
            if (updateManipulator)
            {
                if (ElementHitInfo.TryGetValue(element, out CommandingManipulatorHitInfo hit))
                    hit.TryUpdateHit(manipulator, depth);
                else
                {
                    ElementHitInfo[element] = new CommandingManipulatorHitInfo()
                    {
                        manipulator = manipulator,
                        depth = depth
                    };
                }
            }
        }
#if UNITY_EDITOR
        [CustomEditor(typeof(ManipulatorBasedReceiverFinder))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ManipulatorBasedReceiverFinder> { }
#endif
    }

    public struct CommandingManipulatorHitInfo
    {
        public Manipulator manipulator;
        public int depth;

        public void TryUpdateHit(Manipulator newManip, int newDepth)
        {
            if (newDepth < depth)
            {
                manipulator = newManip;
                depth = newDepth;
            }
        }
    }
}

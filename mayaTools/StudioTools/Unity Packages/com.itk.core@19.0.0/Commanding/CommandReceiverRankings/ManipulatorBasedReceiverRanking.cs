using System.Collections;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [RequireComponent(typeof(ManipulatorBasedReceiverFinder))]
    [InspectorHelp("Command Ranking for elements near active manipulators.",
        "There is a hard dependency on ManipulatorBasedReceiverFinder for this component.")]
    public class ManipulatorBasedReceiverRanking : CommandReceiverRanking
    {
        [Depend(Flags = DependFlags.Sibling)] public ManipulatorBasedReceiverFinder Finder;
        
        [Tooltip("Ranking score given to the manipulator's target element")]
        [Min(0)]
        public float TargetScore = 10f;

        [Tooltip("Every step up the ancestor tree from the manipulator's target element multiplies the score by this amount")]
        [Range(0,1)]
        public float AncestorStepDecay = 0.75f;

        [Tooltip("Min ranking score for an element in the scene hierarchy of the manipulator's target element")]
        [Min(0)]
        public float HierarchyMinScore = 2f;

        public override float Rank(PotentialCommandReceiver receiver)
        {
            var element = receiver.ReceivingElement;
            if (!Finder.ElementHitInfo.ContainsKey(element))
                return 0f;

            var clipModel = element.GetComponent<ClipModel>();
            if (clipModel && clipModel.IsFullyClipped)
                return 0;

            var info = Finder.ElementHitInfo[element];
            if (info.depth == 0)
                return TargetScore * receiver.Weight;
            else
                return Mathf.Max(HierarchyMinScore, TargetScore * Mathf.Pow(AncestorStepDecay, info.depth)) * receiver.Weight;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(ManipulatorBasedReceiverRanking))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ManipulatorBasedReceiverRanking> { }

#endif
    }
}

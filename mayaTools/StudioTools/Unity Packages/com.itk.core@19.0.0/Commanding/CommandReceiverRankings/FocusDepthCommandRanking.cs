using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Command Ranking that favors elements that are in the hierarchy of the focus element.",
       "Only the focus element or an element in its ancestor tree is considered a valid receiver in this ranking.")]
    public class FocusDepthCommandRanking : CommandReceiverRanking
    {
        [Depend] public FocusManager FocusManager;
        [Depend] public InputRouter InputRouter;

        [Tooltip("The FocusElement starts with this weight multiplier.")]
        [Min(0)]
        public float FocusMultiplier = 10f;
        [Tooltip("Every step up the ancestor tree from the focus element multiplies the multiplier by this amount")]
        [Range(0, 1)]
        public float AncestorStepDecay = 0.8f;
        [Tooltip("Multiplier will never decay below this value")]
        [Min(0)]
        public float MinDecayValue = 1f;

        private Element[] BubbleRoute = null;
        public override void PreRankingSetup()
        {
            BubbleRoute = null;
            if (FocusManager.FocusElement)
            {
                BubbleRoute = InputRouter.GetBubbleRoute(FocusManager.FocusElement);
            }
        }

        public override float Rank(PotentialCommandReceiver receiver)
        {
            if (BubbleRoute == null)
                return 0f;

            float finalMultiplier = 0f;
            float multiplier = FocusMultiplier;
            foreach (var element in BubbleRoute)
            {
                if (element == receiver.ReceivingElement)
                {
                    finalMultiplier = Mathf.Max(multiplier, MinDecayValue);
                    break;
                }

                multiplier *= AncestorStepDecay;
            }

            return finalMultiplier * receiver.Weight;
        }
#if UNITY_EDITOR
        [CustomEditor(typeof(FocusDepthCommandRanking))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FocusDepthCommandRanking> { }
#endif
    }
}

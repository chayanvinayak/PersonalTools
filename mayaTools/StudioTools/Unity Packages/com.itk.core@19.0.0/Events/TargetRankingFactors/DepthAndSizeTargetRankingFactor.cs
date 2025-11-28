using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Target Ranking Factor that favors small elements and elements deeper in the hierarchy.",
       "This component only has effect when applied to the InputRouter. All ranking factors on the InputRouter will be used to score which element a manipulator is targeting.")]
    public class DepthAndSizeTargetRankingFactor : TargetRankingFactor
    {
        [Tooltip("Route depth score formula: routeLenth * RouteLengthScalar. 'routeLength' is the hierarchy tree depth from its most ancestor Element parent.")]
        public float RouteLengthScalar = 0.01f;
        [Tooltip("Score formula: Clamp01( AreaValue1 - area / (AreaValue2 ^ 3) / AreaValue3 )")]
        public float AreaValue1 = 0.09f;
        public float AreaValue2 = 0.2f;
        public float AreaValue3 = 5f;

        protected override float Rank (TargetRankingData manipulatorData)
        {
            var element = manipulatorData.Element;
            var routeLength = element.EnableTargetAssist ? manipulatorData.Element.InputRouter.GetBubbleRoute(element).Length : 0f;
            var area = element.EnableTargetAssist ? manipulatorData.Area : 0f;

            return (element.EnableTargetAssist ? routeLength * RouteLengthScalar + Mathf.Clamp01(AreaValue1 - area / (AreaValue2 * AreaValue2 * AreaValue2) / AreaValue3) : // prefer deep/small elements
                                                                -100.0f); // avoid-non-target assisted if it's not primary
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(DepthAndSizeTargetRankingFactor))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<DepthAndSizeTargetRankingFactor> { }
#endif
    }
}

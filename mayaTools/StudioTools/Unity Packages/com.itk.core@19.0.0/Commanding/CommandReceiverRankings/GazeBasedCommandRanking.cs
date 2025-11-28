using UnityEngine;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("Command Ranking that favors elements closer to the gaze vector, and closer to the HMD origin.",
   "There is a hard dependency on GazeBasedCommandReceiverFinder for this component.")]
    public class GazeBasedCommandRanking : CommandReceiverRanking
    {
        [Depend(Flags = DependFlags.Sibling)] public GazeBasedCommandReceiverFinder GazeFinder;
        [Depend] public HeadSkeleton HeadSkeleton;

        [Min(0)]
        public float depthScale;
        public AnimationCurve depthCurve;
        [Min(0)]
        public float fovAngleScale;
        public AnimationCurve fovAngleCurve;

        Vector3 gazeOrigin;
        Vector3 gazeDirection;
        public override void PreRankingSetup()
        {
            gazeOrigin = HeadSkeleton.CenterEye.position;
            gazeDirection = HeadSkeleton.CenterEye.forward;
        }
                                           
        public override float Rank(PotentialCommandReceiver receiver)
        {
            if (!GazeFinder.HitElements.ContainsKey(receiver.ReceivingElement))
                return 0;

            var clipModel = receiver.ReceivingElement.GetComponent<ClipModel>();
            if (clipModel && clipModel.IsFullyClipped)
                return 0;    

            var info = GazeFinder.HitElements[receiver.ReceivingElement];
            var collider = GazeBasedCommandReceiverFinder.ColliderForCollisionInfo(info);

            float distFromRay = Vector3.Cross(collider.bounds.center - gazeOrigin, gazeDirection).magnitude;
            float depth = Vector3.Dot(collider.bounds.center - gazeOrigin, gazeDirection);
            float fov = Mathf.Atan2(distFromRay, depth) * Mathf.Rad2Deg;

            float depthNorm = Mathf.Clamp01(depth / GazeFinder.MaxDistance);
            float fovNorm = Mathf.Clamp01(fov / GazeFinder.Fov);

            float depthMultiplier = depthCurve.Evaluate(depthNorm) * depthScale;
            float fovMultiplier = fovAngleCurve.Evaluate(fovNorm) * fovAngleScale;

            return depthMultiplier * fovMultiplier * receiver.Weight;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(GazeBasedCommandRanking))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<GazeBasedCommandRanking> { }
#endif
    }
}

using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/AvatarHandBonesFromSkeleton")]
    [InspectorHelp("Syncronizes the hand model bones with the ITK Skeleton bones.",
                   "These are independent to allow for some degree of re-targeting if needed.\n")]
    public class AvatarHandBonesFromSkeleton : DependBehavior
    {
        public Chirality Chirality;
        public bool GhostHand = false;
        [Depend(FilterMethodName = nameof(FilterHandSkeleton))] public HandSkeletonController HandSkeletonController;
        [Depend(Flags = DependFlags.Sibling)] public SkinnedMeshRenderer Renderer;
        Dictionary<HandFrame, Transform> BoneMap;

        bool FilterHandSkeleton(HandSkeletonController controller) => controller.Chirality == Chirality;

        static readonly Dictionary<HandFrame, string> LeftBoneMap = new Dictionary<HandFrame, string>()
        {
            { HandFrame.Wrist, "b_l_wrist" },
            { HandFrame.ThumbMetacarpal, "b_l_thumb0" },
            { HandFrame.ThumbProximal, "b_l_thumb1" },
            { HandFrame.ThumbIntermediate, "b_l_thumb2" },
            { HandFrame.ThumbDistal, "b_l_thumb3" },
            { HandFrame.IndexProximal, "b_l_index1" },
            { HandFrame.IndexIntermediate, "b_l_index2" },
            { HandFrame.IndexDistal, "b_l_index3" },
            { HandFrame.MiddleProximal, "b_l_middle1" },
            { HandFrame.MiddleIntermediate, "b_l_middle2" },
            { HandFrame.MiddleDistal, "b_l_middle3" },
            { HandFrame.RingProximal, "b_l_ring1" },
            { HandFrame.RingIntermediate, "b_l_ring2" },
            { HandFrame.RingDistal, "b_l_ring3" },
            { HandFrame.PinkyMetacarpal, "b_l_pinky0" },
            { HandFrame.PinkyProximal, "b_l_pinky1" },
            { HandFrame.PinkyIntermediate, "b_l_pinky2" },
            { HandFrame.PinkyDistal, "b_l_pinky3" },
        };

        static readonly Dictionary<HandFrame, string> RightBoneMap = new Dictionary<HandFrame, string>()
        {
            { HandFrame.Wrist, "b_r_wrist" },
            { HandFrame.ThumbMetacarpal, "b_r_thumb0" },
            { HandFrame.ThumbProximal, "b_r_thumb1" },
            { HandFrame.ThumbIntermediate, "b_r_thumb2" },
            { HandFrame.ThumbDistal, "b_r_thumb3" },
            { HandFrame.IndexProximal, "b_r_index1" },
            { HandFrame.IndexIntermediate, "b_r_index2" },
            { HandFrame.IndexDistal, "b_r_index3" },
            { HandFrame.MiddleProximal, "b_r_middle1" },
            { HandFrame.MiddleIntermediate, "b_r_middle2" },
            { HandFrame.MiddleDistal, "b_r_middle3" },
            { HandFrame.RingProximal, "b_r_ring1" },
            { HandFrame.RingIntermediate, "b_r_ring2" },
            { HandFrame.RingDistal, "b_r_ring3" },
            { HandFrame.PinkyMetacarpal, "b_r_pinky0" },
            { HandFrame.PinkyProximal, "b_r_pinky1" },
            { HandFrame.PinkyIntermediate, "b_r_pinky2" },
            { HandFrame.PinkyDistal, "b_r_pinky3" },
        };

        protected override void Start()
        {
            base.Start();
            // convert the name maps into transform maps
            var mapName = Chirality == Chirality.Left ? LeftBoneMap : RightBoneMap;
            BoneMap = new Dictionary<HandFrame, Transform>();
            foreach (var kvp in mapName)
            {
                if (Renderer.rootBone.name == kvp.Value)
                {
                    BoneMap[kvp.Key] = Renderer.rootBone;
                }
                else
                {
                    var bone = Renderer.rootBone.FindRecursive(kvp.Value);
                    if (bone)
                    {
                        BoneMap[kvp.Key] = bone;
                    }
                    else
                    {
                        Debug.Log($"Avatar bone not found {kvp.Value}.");
                    }
                }
            }
        }

        void LateUpdate()
        {
            SyncBones();
        }

        void SyncBones()
        {
            var flattenedSnapshot = GhostHand ? HandSkeletonController.FlattenedGhostSnapshot : HandSkeletonController.FlattenedVirtualSnapshot;
            BoneMap[HandFrame.Wrist].localScale = flattenedSnapshot.WristScale * Vector3.one;
            foreach (var binding in flattenedSnapshot.Bindings)
            {
                if (BoneMap.TryGetValue(binding.HandFrame, out var boneTransform))
                {
                    boneTransform.SetWorldPose(binding.Pose);
                }
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(AvatarHandBonesFromSkeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<AvatarHandBonesFromSkeleton> { }
#endif
    }
}

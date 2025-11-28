using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("Finds potential command receivers based on gaze FoV.",
       "Does raycasts to find find elements within the gaze FoV. Tunable max distance and FoV angle")]
    public class GazeBasedCommandReceiverFinder : DependBehavior, ICommandReceiverFinder
    {
        [Group(InspectorGroups.Debugging)]
        [Depend(Flags = DependFlags.Optional | DependFlags.Scene)] public DebugVisualizer DebugVisualizer;
        public enum DebugVisualizerFlags
        {
            None = 0,
            ValidReceivers = 1 << 1,
            FovBox = 1 << 2
        }
        [EnumFlag] [Group(InspectorGroups.Debugging)] public DebugVisualizerFlags DebugVisualization;
        [Group(InspectorGroups.Debugging)] public Color BoxColor;
        [Group(InspectorGroups.Debugging)] public Color ReceiverColor;

        [Depend] public HeadSkeleton HeadSkeleton;
        public float Fov = 20;
        public float MaxDistance = 20;

        public Dictionary<Element, CommandingCollisionInfo> HitElements = new Dictionary<Element, CommandingCollisionInfo>();
        private List<PotentialCommandReceiver> Receivers = new List<PotentialCommandReceiver>();

        protected override void Start()
        {
            base.Start();
            if (cachedColliderHitBuffer == null) cachedColliderHitBuffer = new Collider[64];
        }

        IEnumerable<PotentialCommandReceiver> ICommandReceiverFinder.GetPotentialReceivers(CommandBinding validCommands)
        {
            Receivers.Clear();
            HitElements.Clear();
            if (!isActiveAndEnabled)
                return Receivers;

            GatherReceivers(validCommands);
            UpdateDebugElementVisualization();
            return Receivers;
        }

        static Collider[] cachedColliderHitBuffer;

        private void GatherReceivers(CommandBinding commands)
        {
            Vector3 gazePosition = HeadSkeleton.CenterEye.position;
            Vector3 gazeDirection = HeadSkeleton.CenterEye.forward;

            float fovMaxRadius = Mathf.Tan(Mathf.Deg2Rad * Fov / 2f) * MaxDistance;
            Vector3 halfExtents = new Vector3(fovMaxRadius/2f, fovMaxRadius/2f, MaxDistance/2f);
            Vector3 center = gazePosition + gazeDirection *  MaxDistance / 2f;
            if (DebugVisualizer != null && (DebugVisualization & DebugVisualizerFlags.FovBox) > 0)
            {
                DebugVisualizer.NotifyBox(new Pose(center, HeadSkeleton.CenterEye.rotation), halfExtents, BoxColor, 5f);
            }

            //Do a simple box overlap test to approximate FOV cone.
            BoxOverlapElements(center, HeadSkeleton.CenterEye.rotation, halfExtents);

            foreach(var pair in HitElements)
            {
                var element = pair.Key;
                foreach (var info in commands.Commands)
                {
                    if (element.CanHandleCommand(info.Command))
                        Receivers.Add(new PotentialCommandReceiver(element, info.Command, info.Weight));
                }
            }
        }
        
        static public Collider ColliderForCollisionInfo(CommandingCollisionInfo info)
        {
            if (info.Depth == ElementCollisionDepth.Hit)
                return info.Element.HitCollider;
            else if (info.Depth == ElementCollisionDepth.Hover)
                return info.Element.HoverCollider;
            else if (info.Depth == ElementCollisionDepth.Proximity)
                return info.Element.ProximityCollider;
            return null;
        }

        private void BoxOverlapElements(Vector3 center, Quaternion orientation, Vector3 halfExtents)
        {
            int numHits = 0;
            while (true)
            {
                numHits = Physics.OverlapBoxNonAlloc(center, halfExtents, cachedColliderHitBuffer, orientation);
                if (numHits >= cachedColliderHitBuffer.Length)
                    cachedColliderHitBuffer = new Collider[cachedColliderHitBuffer.Length * 2];
                else
                    break;
            }

            //For everything hit, add it to the list of hit elements, saving off the collider depth.
            for (int i = 0; i < numHits; ++i)
            {
                var collider = cachedColliderHitBuffer[i];
                var element = collider.GetComponentInParent<Element>();
                if (element)
                {
                    var depth = element.HitCollider == collider ? ElementCollisionDepth.Hit :
                                element.HoverCollider == collider ? ElementCollisionDepth.Hover :
                                element.ProximityCollider == collider ? ElementCollisionDepth.Proximity : ElementCollisionDepth.None;

                    if (depth == ElementCollisionDepth.None)
                        continue;

                    CommandingCollisionInfo existingValue;
                    if (!HitElements.TryGetValue(element, out existingValue))
                    {
                        HitElements[element] = new CommandingCollisionInfo()
                        {
                            Element = element,
                            Depth = depth
                        };
                    }
                    else if (depth > existingValue.Depth)
                    {
                        existingValue.Depth = depth;
                    }
                }
            }
        }

        private void UpdateDebugElementVisualization()
        {
            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ValidReceivers) > 0)
            {
                Vector3 origin = HeadSkeleton.CenterEye.position;
                foreach (var receiver in Receivers)
                {
                    var collider = ColliderForCollisionInfo(HitElements[receiver.ReceivingElement]);
                    DebugVisualizer.NotifyLine(origin, collider.bounds.center, ReceiverColor, 5f);
                }
            }
        }
#if UNITY_EDITOR
        [CustomEditor(typeof(GazeBasedCommandReceiverFinder))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<GazeBasedCommandReceiverFinder> { }
#endif
    }

    public struct CommandingCollisionInfo
    {
        public Element Element;
        public ElementCollisionDepth Depth;
    }
}

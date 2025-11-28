using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    public class ElementCollisionInfo
    {
        public Element Element;
        public ElementCollisionDepth Depth;
        public float DistanceToTargetPoint;
    }

    // Annoying duplicate of RaycastHit.  We are doing custom raycasts, which require us to construct our own
    // Raycast hit results.  Unfortunately RaycastHit.collider is read-only.
    public struct CustomHit
    {
        public Collider collider;
        public float distance;
        public Vector3 point;
        public Vector3 normal;
        public float distanceFromPrimaryRay;
        public bool fromPrimary;

        public CustomHit(RaycastHit hit)
        {
            collider = hit.collider;
            distance = hit.distance;
            point = hit.point;
            normal = hit.normal;
            distanceFromPrimaryRay = 0f;
            fromPrimary = false;
        }

        public CustomHit(Collider collider, RaycastHit hit)
        {
            this.collider = collider;
            distance = hit.distance;
            point = hit.point;
            normal = hit.normal;
            distanceFromPrimaryRay = 0f;
            fromPrimary = false;
        }
    }

    public enum RaycastResult
    {
        Miss,
        Hit,
        HitElement,
        HitElementAndContinue, // sometimes we want to hit a hyster collider, but only if we're not also hitting the non-hyster collider
    }

    public enum ConecastResult
    {
        Miss,
        HitElementSecondary, // secondary rays only hit elements
        HitPrimary,
        HitElementPrimary,
    }

    public enum InteractionManagerPhase
    {
        Setup,
        TrackOrigin,
        ResolveTargetTransform,
        TrackTarget,
        CollisionEvents,
        GazeEvents,
        ManipulatorEvents,
        Complete,
    }

    [Flags]
    public enum TargetAssistFlags
    {
        None = 0,
        HintTransform = 1 << 0,
        HintButtonStrength = 1 << 1,
        CursorButtonStrength = 1 << 2,
        All = -1,
    }

    [Serializable]
    public class InteractionManagerPhaseEvent : UnityEvent<InteractionManagerPhase> { }

    [AddComponentMenu("ITK/Core/InteractionManager")]
    [InspectorHelp("Connects Manipulators with Elements (and components on the same GameObject)",
                   "InteractionManager performs collision detection and determines manipulator target elements.")]
    public class InteractionManager : DependBehavior, ISupportDependCaching
    {
        [Depend] public DeviceManager DeviceManager;
        [Depend] public InputRouter InputRouter;
        [Depend] public HeadSkeleton HeadSkeleton;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public DebugVisualizer DebugVisualizer;

        public bool AllowMultipleHoverAndHit = true;
        public bool AllowHiddenTargets = false;
        public float HiddenTargetDistanceFactor = 0.8f;

        [Flags]
        public enum DebugVisualizerFlags
        {
            None = 0,
            Transforms = 1 << 0,
            ManipulatorCollisions = 1 << 1,
            ElementCollisions = 1 << 2,
            OriginElementRanks = 1 << 3,
            TargetElementRanks = 1 << 4,
            Tracking = 1 << 5,
            Captures = 1 << 6,
            PrimaryRays = 1 << 7,
            SecondaryRays = 1 << 8,
            RaycastFiltering = 1 << 9,
            Buttons = 1 << 10,
            Moves = 1 << 11,
            GazeEvents = 1 << 12,
            GazeExtras = 1 << 13,
            PokeRelease = 1 << 14,
            PokeStrength = 1 << 15,
            ConecastHits = 1 << 16,
            PrimaryHitPoint = 1 << 17,
            HiddenTargetRay = 1 << 18,
            PokeScoring = 1 << 19,
        }


        public float PokeHysteresis = 0.01f;

        [Tooltip("Boosts highest ranking poke candidate when considered on subsequent pass.")]
        public float PokeContinuityScoreBoost = 0;

        [EnumFlag]
        [Group(InspectorGroups.Debugging)]
        public DebugVisualizerFlags DebugVisualization;

        [Tooltip("Limits the FOV of all manipulators")]
        [Group(InspectorGroups.SecondaryRays)]
        public float MaxFOV = 100.0f;

        [Tooltip("Conecasting is done by stochastically shooting rays. This determines the minimum number of rays per frame for each manipulator.")]
        [Group(InspectorGroups.SecondaryRays)]
        public int MinStochasticRays = 3;

        [Tooltip("Conecasting is done by stochastically shooting rays. This determines the maximum number of rays per frame for each manipulator.")]
        [Group(InspectorGroups.SecondaryRays)]
        public int MaxStochasticRays = 12;

        [Tooltip("Applies a multiplier to all manipulator FOV")]
        [Group(InspectorGroups.SecondaryRays)]
        public float TargetAssistFactor = 1.0f;

        [Group(InspectorGroups.SecondaryRays)]
        [EnumFlag]
        public TargetAssistFlags TargetAssist = TargetAssistFlags.All;

        public LayerMask ManipulatorLayerMask = Physics.DefaultRaycastLayers; // used to determine what colliders are hit by rays

        [Group(InspectorGroups.Events)] public UnityEventOfManipulator AcquiredCapture;
        [Group(InspectorGroups.Events)] public UnityEventOfManipulator ReleasingCapture;
        [Group(InspectorGroups.Events)] public InteractionManagerPhaseEvent BeforePhase;
        [Group(InspectorGroups.Events)] public InteractionManagerPhaseEvent AfterPhase;

        Action<Manipulator> cachedSetup, cachedTrackOrigin, cachedResolveTargetTransform, cachedTrackTarget, cachedCollisionEvents, cachedGazeEvents, cachedManipulatorEvents, cachedComplete;

        // These are used to avoid allocating since this gets called frequently
        static Collider[] cachedColliderBuffer; // so we can use NoAlloc versions of physics queries
        static Collider[] cachedColliderBuffer2; // TrackTarget needs to do two collision queries, so we pre-allocate buffers for it
        static RaycastHit[] cachedRaycastBuffer;
        static List<CustomHit> cachedCustomHitList = new List<CustomHit>();
        static Comparison<CustomHit> cachedCustomHitDistanceComparison = (h1, h2) => h1.distance.CompareTo(h2.distance);
        static List<CustomHit> candidateRayHits = new List<CustomHit>();
        static Func<CustomHit, bool /*isPrimary*/, RaycastResult> IdentityRaycastFilter => (_, __) => RaycastResult.Hit;
        static Dictionary<Element, ElementCollisionInfo> cachedEmptyCollisionInfo;

        private Dictionary<Manipulator, Element> ManipulatorToLastBestElement = new Dictionary<Manipulator, Element>();

        protected override void Start()
        {
            // we don't want to allocate these every frame
            cachedSetup                  = Phase_Setup;
            cachedTrackOrigin            = Phase_TrackOrigin;
            cachedResolveTargetTransform = Phase_ResolveTargetTransform;
            cachedTrackTarget            = Phase_TrackTarget;
            cachedCollisionEvents        = Phase_CollisionEvents;
            cachedGazeEvents             = Phase_GazeEvents;
            cachedManipulatorEvents      = Phase_ManipulatorEvents;
            cachedComplete               = Phase_Complete;

            if (cachedEmptyCollisionInfo == null) cachedEmptyCollisionInfo = new Dictionary<Element, ElementCollisionInfo>();
            if (cachedColliderBuffer == null) cachedColliderBuffer = new Collider[32];
            if (cachedRaycastBuffer == null) cachedRaycastBuffer = new RaycastHit[64];
            base.Start();
        }

        void Update()
        {
            // The InteractionManager performs a series of phases, that each sweep over all manipulators and perform some action.
            // Other components can listen to the events between the phases to hook into the process
            Phase(cachedSetup, InteractionManagerPhase.Setup);
            Phase(cachedTrackOrigin, InteractionManagerPhase.TrackOrigin);
            Phase(cachedResolveTargetTransform, InteractionManagerPhase.ResolveTargetTransform);
            Phase(cachedTrackTarget, InteractionManagerPhase.TrackTarget);
            Phase(cachedCollisionEvents, InteractionManagerPhase.CollisionEvents);
            Phase(cachedGazeEvents, InteractionManagerPhase.GazeEvents);
            Phase(cachedManipulatorEvents, InteractionManagerPhase.ManipulatorEvents);
            Phase(cachedComplete, InteractionManagerPhase.Complete);
        }

        void Phase(Action<Manipulator> phaseAction, InteractionManagerPhase phase)
        {
            BeforePhase?.Invoke(phase);
            var dm = DeviceManager;
            for (int driverIndex = 0; driverIndex < dm.Drivers.Count; ++driverIndex)
            {
                var driver = dm.Drivers[driverIndex];
                for (int deviceIndex = 0; deviceIndex < driver.Devices.Count; ++deviceIndex)
                {
                    var device = driver.Devices[deviceIndex];
                    for (int manipulatorIndex = 0; manipulatorIndex < device.Manipulators.Count; ++manipulatorIndex)
                    {
                        var manipulator = device.Manipulators[manipulatorIndex];
                        phaseAction(manipulator);
                    }
                }
            }
            AfterPhase?.Invoke(phase);
        }

        void Phase_Setup(Manipulator manipulator)
        {
            FlipCollisionInfo(manipulator.TargetTracking);
            FlipCollisionInfo(manipulator.OriginTracking);
            manipulator.ApplyTransformFilters(HeadSkeleton.Skeleton.TrackingSpace);
        }

        void Phase_TrackOrigin(Manipulator manipulator)
        {
            manipulator.OriginTracking.Element = null;
            // Compute the current collision depths for each element of the origin
            if (manipulator.IsActive) // inactive manipulators don't track their origin
            {
                TrackTransformPoint(manipulator, manipulator.OriginTracking, DebugVisualizerFlags.OriginElementRanks);

                if (DebugVisualizer)
                {
                    if ((DebugVisualization & DebugVisualizerFlags.Tracking) != 0)
                        DebugVisualizer.DrawText($"Origin Tracking: {manipulator} => {manipulator.OriginTracking.Element} tracking {manipulator.OriginTracking.CollisionInfo.Keys.Count()} elements");
                    if ((DebugVisualization & DebugVisualizerFlags.Transforms) != 0)
                        DebugVisualizer.DrawTransform(manipulator.transform, Color.cyan);
                }
            }
        }

        void Phase_ResolveTargetTransform(Manipulator manipulator)
        {
            manipulator.TargetAssisted = false;
            if (manipulator.IsActive)
            {
                manipulator.GotHit = false;

                if (manipulator.IsCaptured)
                {
                    ManipulatorToLastBestElement.Remove(manipulator);
                    // captured targets are held at a fixed distance from their origin, at a fixed relative rotation.
                    manipulator.TargetTransform.SetPositionAndRotation(manipulator.transform.position + manipulator.CapturedTargetRayOffset * manipulator.transform.rotation * Vector3.forward * manipulator.CapturedTargetDistance,
                                                                       manipulator.transform.rotation * manipulator.CapturedCursorRotationOffset);
                    manipulator.PrimaryHitPoint = manipulator.TargetTransform.position;
                    manipulator.GotHit = true;
                }
                else if (manipulator.HasAnyTags(ManipulatorTags.Poke))
                {
                    var (nColliders, colliders) = OverlapSphere(manipulator.transform.position, manipulator.MaxTargetDistance);

                    var pos = manipulator.transform.position;

                    ManipulatorToLastBestElement.TryGetValue(manipulator, out var lastBestElement);

                    Element bestElement = null;
                    var closestHit = Vector3.zero;
                    var bestScore = float.MinValue;

                    for (var i = 0; i < nColliders; i++)
                    {
                        var col = colliders[i];

                        // if it's a custom collider hull and missed the actual collider, skip
                        var customCollider = col.GetComponent<ICustomCollider>();
                        if (customCollider != null && !customCollider.OverlapSphere(manipulator.transform.position, manipulator.MaxTargetDistance, ManipulatorLayerMask))
                            continue;

                        // skip if it doesn't have an associated element
                        var element = GetHitElement(col);
                        if (!element || col != element.RawHitCollider || !manipulator.SupportedByTagMask(element.ManipulatorMask))
                            continue;

                        var hit = GetClosestPoint(col, pos);

                        // skip if it's outside the manipulator's fov
                        if (!EnsureWithinCone(hit, manipulator.transform.position, manipulator.transform.rotation, manipulator.MaxTargetDistance, manipulator.FOV))
                            continue;

                        // skip if it's clipped entirely or such that the closest unclipped point is no longer closest overall
                        var clipModel = GetClipModel(element);
                        if (clipModel && clipModel.IsPointClipped(hit))
                        {
                            if (!clipModel.ClosestPoint(ref hit))
                                continue;
                        }

                        // TODO: this should be refactored into collision ranking factors.
                        var pokeDistance = Vector3.Distance(pos, hit);
                        var scoreDistance = Mathf.Clamp01(1f - pokeDistance * manipulator.MaxTargetDistance);
                        scoreDistance *= scoreDistance; // square it for non-linear falloff
                        var routeLength = InputRouter.GetBubbleRoute(element).Length;
                        var scoreRoute = routeLength * 0.0001f; // prefer deeper elements a little bit
                        var score = scoreDistance + scoreRoute;

                        var isLastBest = element == lastBestElement;
                        if (isLastBest)
                        {
                            score += PokeContinuityScoreBoost;
                        }

                        if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.PokeScoring) != 0)
                        {
                            var isBoosted = isLastBest && PokeContinuityScoreBoost > 0;
                            DebugVisualizer.DrawText($"{ (isBoosted ? "Boosted" : "") } Ranking Poke: {element}={score} (dist = {pokeDistance} => {scoreDistance}, route = {scoreRoute})");
                            DebugVisualizer.DrawPoint(hit, 0.005f, isBoosted ? Color.red : Color.green);
                        }

                        if (score > bestScore)
                        {
                            bestElement = element;
                            closestHit = hit;
                            bestScore = score;
                        }
                    }

                    ManipulatorToLastBestElement[manipulator] = bestElement;
                    if (bestElement)
                    {
                        manipulator.TargetTransform.SetPositionAndRotation(closestHit, GetTargetRotation(manipulator, bestElement, null));
                        manipulator.GotHit = true;
                    }
                    else
                    {
                        manipulator.TargetTransform.SetPositionAndRotation(pos, GetTargetRotation(manipulator, null, null));
                    }
                }
                else if (manipulator.MaxTargetDistance > 0f)
                {
                    switch (Conecast(manipulator, out var raycastHit))
                    {
                        case ConecastResult.HitElementSecondary:
                            var (element, passFilterMask) = GetHitElement(manipulator, ref raycastHit);
                            if (element != null && passFilterMask)
                            {
                                manipulator.TargetTransform.SetPositionAndRotation(raycastHit.point, GetTargetRotation(manipulator, element, raycastHit.normal));
                                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.SecondaryRays) != 0) DebugVisualizer.DrawPoint(raycastHit.point, 0.02f, Color.magenta);
                                manipulator.TargetAssisted = true;
                                manipulator.GotHit = true;
                            }
                            else
                            {
                                throw new Exception($"Secondary rays must hit a valid element {element} {passFilterMask}");
                            }
                            break;
                        case ConecastResult.HitPrimary: // hit a wall or floor or whatever
                            manipulator.TargetTransform.SetPositionAndRotation(raycastHit.point, GetTargetRotation(manipulator, null, raycastHit.normal));
                            manipulator.GotHit = true;
                            break;
                        case ConecastResult.HitElementPrimary:
                            var (element2, passFilterMask2) = GetHitElement(manipulator, ref raycastHit);
                            if (element2 == null || !passFilterMask2) throw new Exception("HitElementPrimary must find an element");
                            manipulator.TargetTransform.SetPositionAndRotation(raycastHit.point, GetTargetRotation(manipulator, element2, raycastHit.normal));
                            manipulator.GotHit = true;
                            break;
                        default:
                            // hit nothing, but still might hover/prox, so we put it X meters in the direction of the ray.
                            manipulator.TargetTransform.SetPositionAndRotation(manipulator.transform.TransformPoint(Vector3.forward * manipulator.MaxTargetDistance),
                                                                               GetTargetRotation(manipulator, null, null));
                            break;

                    }
                }
                else
                {
                    manipulator.TargetTransform.SetPositionAndRotation(manipulator.transform.position,
                                                                       GetTargetRotation(manipulator, null, null));
                }
            }

            SetPokeButtonStrength(manipulator);
            manipulator.ApplyVelocityFilters();
        }

        void Phase_TrackTarget(Manipulator manipulator)
        {
            manipulator.TargetTracking.Element = null;
            // Compute the current collision depths for each element of the origin
            if (manipulator.IsActive) // inactive manipulators don't track their origin
            {
                /* an optimization like this should be possible, but below is broken so disabling for now.
                if (Vector3.Distance(manipulator.OriginTracking.Transform.position, manipulator.TargetTracking.Transform.position) < manipulator.Size)
                {
                    // it's basically at the same spot as the origin, so just copy the results rather than duplicate them.
                    foreach (var kvp in manipulator.OriginTracking.CollisionInfo)
                    {
                        manipulator.TargetTracking.CollisionInfo.Add(kvp.Key, kvp.Value);
                    }
                }
                else
                {
                */
                TrackTransformPoint(manipulator, manipulator.TargetTracking, DebugVisualizerFlags.TargetElementRanks);
                //}

                if (DebugVisualizer)
                {
                    if (manipulator.IsCaptured && (DebugVisualization & DebugVisualizerFlags.Captures) != 0)
                    {
                        DebugVisualizer.DrawText($"Captured: {manipulator} => {manipulator.CapturedBy}");
                        var plane = manipulator.Device.Captured.TargetHitPlane;
                        DebugVisualizer.DrawPlane(manipulator.CapturedBy.transform.TransformPoint(plane.ClosestPointOnPlane(manipulator.CapturedBy.transform.InverseTransformPoint(manipulator.TargetTransform.position))),
                                                  manipulator.CapturedBy.transform.TransformDirection(plane.normal), 0.05f, Color.yellow);
                    }
                    if ((DebugVisualization & DebugVisualizerFlags.Tracking) != 0)
                        DebugVisualizer.DrawText($"Target Tracking: {manipulator} => {manipulator.TargetTracking.Element} tracking {manipulator.TargetTracking.CollisionInfo.Keys.Count()} elements");
                    if ((DebugVisualization & DebugVisualizerFlags.Transforms) != 0)
                        DebugVisualizer.DrawTransform(manipulator.TargetTransform, Color.magenta);
                }
            }
        }

        void Phase_CollisionEvents(Manipulator manipulator)
        {
            //if (manipulator.IsActive)  we need to do this even if not active because we might need to release collision/buttons/capture on previously tracked elements
            {
                var oldCollisionInfo = manipulator.TargetTracking.OldCollisionInfo;
                var collisionInfo = manipulator.TargetTracking.CollisionInfo;

                // handle target only manipulators special, they still track
                var isTargetOnly = manipulator.IsTargetOnly;
                var wasTargetOnly = manipulator.WasTargetOnly;
                manipulator.WasTargetOnly = isTargetOnly; // store this for next time
                // target only manipulators act as if they don't collide with anything for eventing purposes (yet CollisionInfo still tracks what they would have targeted)
                if (isTargetOnly) collisionInfo = cachedEmptyCollisionInfo;
                if (wasTargetOnly) oldCollisionInfo = cachedEmptyCollisionInfo;

                // Removed elements
                foreach (Element oldElement in oldCollisionInfo.Keys)
                {
                    if (!collisionInfo.ContainsKey(oldElement))
                    {
                        Element noLongerHitElement = oldElement;
                        SendCollisionEvents(InputRouter.GetBubbleRoute(noLongerHitElement), manipulator, oldCollisionInfo[noLongerHitElement].Depth, ElementCollisionDepth.None);

                        // Manipulators could get stuck if they go inactive while down/captured, or if the element is killed, so release them now.
                        if (noLongerHitElement == null || !manipulator.IsActive)
                        {
                            ReleaseCapture(manipulator);
                        }
                    }
                }
                // Added elements
                foreach (Element newElement in collisionInfo.Keys)
                {
                    if (!oldCollisionInfo.ContainsKey(newElement))
                    {
                        Element newlyHitElement = newElement;
                        SendCollisionEvents(InputRouter.GetBubbleRoute(newlyHitElement), manipulator, ElementCollisionDepth.None, collisionInfo[newlyHitElement].Depth);
                    }
                    else
                    {
                        Element remainingElement = newElement;
                        var oldDepth = oldCollisionInfo[remainingElement].Depth;
                        var curDepth = collisionInfo[remainingElement].Depth;
                        if (oldDepth != curDepth)
                        {
                            SendCollisionEvents(InputRouter.GetBubbleRoute(remainingElement), manipulator, oldDepth, curDepth);
                        }
                    }
                }
            }
        }

        void Phase_GazeEvents(Manipulator manipulator)
        {
            if (manipulator.IsActive && manipulator.HasAllTags(ManipulatorTags.Gaze))
            {
                // Note that we don't have to factor in TargetOnly for gaze
                // because gaze events are sent if TargetOnly is on or off.
                // We also don't have to factor in IsActive because the CollisionInfo
                // will already be empty in that inactive state.
                var oldCollisionInfo = manipulator.TargetTracking.OldCollisionInfo;
                var collisionInfo = manipulator.TargetTracking.CollisionInfo;

                // Removed elements
                foreach (Element oldElement in oldCollisionInfo.Keys)
                {
                    if (!collisionInfo.ContainsKey(oldElement))
                    {
                        Element noLongerHitElement = oldElement;
                        SendGazeEvents(InputRouter.GetBubbleRoute(noLongerHitElement), manipulator, oldCollisionInfo[noLongerHitElement].Depth, ElementCollisionDepth.None);
                    }
                }
                // Added elements
                foreach (Element newElement in collisionInfo.Keys)
                {
                    if (!oldCollisionInfo.ContainsKey(newElement))
                    {
                        Element newlyHitElement = newElement;
                        SendGazeEvents(InputRouter.GetBubbleRoute(newlyHitElement), manipulator, ElementCollisionDepth.None, collisionInfo[newlyHitElement].Depth);
                    }
                    else
                    {
                        Element remainingElement = newElement;
                        var oldDepth = oldCollisionInfo[remainingElement].Depth;
                        var curDepth = collisionInfo[remainingElement].Depth;
                        if (oldDepth != curDepth)
                        {
                            SendGazeEvents(InputRouter.GetBubbleRoute(remainingElement), manipulator, oldDepth, curDepth);
                        }
                    }
                }
            }
        }

        void Phase_ManipulatorEvents(Manipulator manipulator)
        {
            if (manipulator.IsVisible) // factors in  IsTargetOnly
            {
                var targetElement = manipulator.TargetTracking.Element;
                if (targetElement)
                {
                    var route = InputRouter.GetBubbleRoute(targetElement);
                    if (route != null && route.Length > 0)
                        SendManipulatorEvents(manipulator, manipulator.TargetTracking.CollisionInfo[targetElement].Depth, route);
                }
            }
        }

        void Phase_Complete(Manipulator manipulator)
        {
            manipulator.OldButtons = manipulator.GetPressedButtons(); // do this even if we don't send any events
        }

        void TrackTransformPoint(Manipulator manipulator, ManipulatorElementTracking tracking, DebugVisualizerFlags rankDebugFlag)
        {
            var position = tracking.Transform.position;
            var radius = Mathf.Max(manipulator.Size / 2f, 0.005f);
            var (numColliders, tempColliderBuffer) = OverlapSphere(position, radius, true /* triggers? */);
            // we need to tempCollisionBuffer to another array since the Raycast below will re-use this one.
            if (cachedColliderBuffer2 == null || cachedColliderBuffer2.Length < numColliders)
                cachedColliderBuffer2 = new Collider[tempColliderBuffer.Length];
            Array.Copy(tempColliderBuffer, cachedColliderBuffer2, numColliders);

            bool allowTarget = true;
            if (!manipulator.IsCaptured)
            {
                if (!AllowHiddenTargets &&
                    tracking == manipulator.TargetTracking && // don't bother with origins
                    !manipulator.HasAnyTags(ManipulatorTags.Gaze) &&  // don't bother with gaze
                    (manipulator.InteractionDistance & InteractionDistance.FarField) != 0) // only do this for mid/far field, where the paralax is highest
                {
                    var eye = HeadSkeleton.CenterEye.position;
                    var eyeToTarget = position - eye;
                    var customHit = new CustomHit();
                    var result = Raycast(manipulator, eye, eyeToTarget, ref customHit, FilterRaycastForElements(manipulator), true /* primary */, false /* min dist */);
                    if (customHit.distance < eyeToTarget.magnitude * HiddenTargetDistanceFactor)
                    {
                        allowTarget = false;
                    }

                    if ((DebugVisualization & DebugVisualizerFlags.HiddenTargetRay) != 0)
                        DebugVisualizer.DrawRay(eye, eye + eyeToTarget, allowTarget ? Color.yellow : Color.red);
                }
            }

            if (allowTarget)
                for (int i = 0; i < numColliders; ++i)
                {
                    var collider = cachedColliderBuffer2[i];
                    var customCollider = collider.GetComponent<ICustomCollider>();

                    // if it's a custom collider it might hit the hull, but miss the custom collision
                    if (customCollider != null && !customCollider.OverlapSphere(position, radius, ManipulatorLayerMask))
                    {
                        continue;
                    }

                    // Is it clipped?
                    var element = GetHitElement(collider);
                    if (element)
                    {
                        var clipModel = GetClipModel(element);
                        if (clipModel && clipModel.IsPointClipped(position))
                            continue;
                    }

                    float distance = Vector3.Distance(position, customCollider != null ? customCollider.ClosestPoint(position) :
                                                               !(collider is MeshCollider) ? collider.ClosestPoint(position) :
                                                                                             position);
                    TrackElementInfo(manipulator, tracking, collider, distance);
                }

            // This needs to happen after TrackElementInfo
            if (manipulator.IsCaptured) // Direct targeted based on capture
            {
                tracking.CollisionInfo[manipulator.CapturedBy] = new ElementCollisionInfo()
                {
                    Element = manipulator.CapturedBy,
                    Depth = ElementCollisionDepth.Hit,
                };
            }

            tracking.Element = manipulator.CapturedBy != null ? manipulator.CapturedBy : FindBestCollisionElement(manipulator, tracking, rankDebugFlag);

            if (!AllowMultipleHoverAndHit)
            {
                // Only the tracked element can be deeper than Proximity
                foreach (var kvp in tracking.CollisionInfo)
                {
                    kvp.Value.Depth = kvp.Key == tracking.Element ? kvp.Value.Depth : ElementCollisionDepth.Proximity;
                }
            }
        }

        bool IsOriginHitting(Manipulator manipulator) => manipulator.OriginTracking.Element && manipulator.OriginTracking.CollisionInfo[manipulator.OriginTracking.Element].Depth >= ElementCollisionDepth.Hit;

        void SetPokeButtonStrength(Manipulator manipulator)
        {
            // Poke's PressedStrength based on distance to target.
            // Other manipulators get their button strength from the device.
            if (manipulator.HasAllTags(ManipulatorTags.Poke))
            {
                manipulator.ButtonStrength.Primary = !manipulator.GotHit || !manipulator.IsActive ? 0f :
                                                                           Mathf.InverseLerp(manipulator.MaxTargetDistance, manipulator.Size / 2f, Vector3.Distance(manipulator.TargetTransform.position, manipulator.transform.position));

                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.PokeStrength) != 0 && manipulator.ButtonStrength.Primary > 0f)
                {
                    DebugVisualizer.DrawText($"{manipulator} poke strength: {manipulator.ButtonStrength.Primary:F2}");
                }
            }
        }

        static void FlipCollisionInfo(ManipulatorElementTracking tracking)
        {
            // Swap the two dictionaries, so we don't allocate them in the steady state
            (tracking.OldCollisionInfo, tracking.CollisionInfo) = (tracking.CollisionInfo, tracking.OldCollisionInfo);
            // clear the current collision info to prepare for this frame.
            tracking.CollisionInfo.Clear();
        }

        static Vector3 GetClosestPoint(Collider collider, Vector3 point)
        {
            Vector3 closestPoint;
            if (collider.GetComponent<ICustomCollider>() is ICustomCollider customCollider)
            {
                closestPoint = customCollider.ClosestPoint(point);
            }
            else if (!(collider is MeshCollider))
            {
                closestPoint = Physics.ClosestPoint(point, collider, collider.transform.position, collider.transform.rotation);
            }
            else
            {
                // MeshCollider would spam warnings if we didn't special case it.
                closestPoint = point;
            }

            return closestPoint;
        }

        Quaternion GetTargetRotation(Manipulator manipulator, Element element, Vector3? surfaceNormal)
        {
            var orientation = element == null ? CursorOrientation.SurfaceNormal : element.CursorOrientation;
            if (orientation == CursorOrientation.SurfaceNormal && surfaceNormal == null) orientation = CursorOrientation.RayOrigin;
            switch (orientation)
            {
                case CursorOrientation.LocalNegativeZ:
                    return Quaternion.LookRotation(-element.transform.forward);
                case CursorOrientation.SurfaceNormal:
                    return Quaternion.LookRotation(surfaceNormal.Value);
                case CursorOrientation.RayOrigin:
                default:
                    return Quaternion.LookRotation(-manipulator.transform.forward);
            }
        }

        (Element element, bool passMaskFilter) GetHitElement(Manipulator manipulator, ref CustomHit customHit)
        {
            var element = GetHitElement(customHit.collider);
            if (element != null)
            {
                return (element, manipulator.SupportedByTagMask(element.ManipulatorMask));
            }
            return (null, false);
        }

        Element GetHitElement(Collider collider)
        {
            return collider.GetComponentInParent<Element>();
        }

        Func<CustomHit, bool /*isPrimary*/, RaycastResult> FilterRaycastForElements(Manipulator manipulator)
        {
            return (candidate, isPrimary) =>
            {
                var (element, passMaskFilter) = GetHitElement(manipulator, ref candidate);
                if (element != null)
                {
                    if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.RaycastFiltering) != 0)
                    {
                        DebugVisualizer.DrawText($"collider: {candidate.collider} element: {element} isPrimary: {isPrimary} passMaskFilter: {passMaskFilter}");
                        DebugVisualizer.DrawText($"RawHitCollider: { element.RawHitCollider == candidate.collider} RawHoverCollider: { element.RawHoverCollider == candidate.collider} RawProximityCollider: { element.RawProximityCollider == candidate.collider}");
                        DebugVisualizer.DrawText($"RawHitHysteresisCollider: { element.RawHitHysteresisCollider == candidate.collider} RawHoverHysteresisCollider: { element.RawHoverHysteresisCollider == candidate.collider} RawProximityHysteresisCollider: { element.RawProximityHysteresisCollider == candidate.collider}");
                    }

                    // if it doesn't pass the manipulator mask, it still acts as a non-element
                    return element.RawHitCollider == candidate.collider ? (passMaskFilter ? RaycastResult.HitElement : (isPrimary ? RaycastResult.Hit : RaycastResult.Miss)) :
                           element.RawHoverCollider == candidate.collider ? RaycastResult.Miss : // rays don't see hover/prox - that will be factored in later
                           element.RawProximityCollider == candidate.collider ? RaycastResult.Miss :
                           element.RawHitHysteresisCollider == candidate.collider ? RaycastResult.Miss :
                           element.RawHoverHysteresisCollider == candidate.collider ? RaycastResult.Miss :
                           element.RawProximityHysteresisCollider == candidate.collider ? RaycastResult.Miss :
                                                                                            (isPrimary ? RaycastResult.Hit : RaycastResult.Miss); // At this point you may have hit something, but not really an element!

                }
                return isPrimary ? RaycastResult.Hit : RaycastResult.Miss; // hit something, but not an element, secondary rays ignore non-element hits
            };
        }

        ConecastResult Conecast(Manipulator manipulator, out CustomHit raycastHit)
        {
            var position = manipulator.transform.position;
            var direction = manipulator.transform.forward;
            var fov = Mathf.Min(manipulator.FOV, MaxFOV);
            return Conecast(manipulator, position, direction, fov, out raycastHit, FilterRaycastForElements(manipulator));
        }

        public ConecastResult Conecast(Manipulator manipulator, Vector3 position, Vector3 direction, float fov, out CustomHit raycastHit, Func<CustomHit, bool /*isPrimary*/, RaycastResult> filter = null)
        {
            raycastHit = new CustomHit();
            var coneResult = ConecastResult.Miss;
            var result = Raycast(manipulator, position, direction, ref raycastHit, filter, true /* primary */, true /* min dist */);
            if (result == RaycastResult.Hit) coneResult = ConecastResult.HitPrimary;
            if (result > RaycastResult.Hit) coneResult = ConecastResult.HitElementPrimary;
            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.PrimaryRays) != 0 ||
                                   (DebugVisualization & DebugVisualizerFlags.PrimaryHitPoint) != 0)
                DebugVisualizer.DrawText($"Conecast Primary: {result} {raycastHit.point.ToDebugString()} {raycastHit.distance:F3}");
            var primaryPoint = result == RaycastResult.Miss ? manipulator.transform.TransformPoint(0, 0, manipulator.MaxTargetDistance) : raycastHit.point;
            manipulator.PrimaryHitPoint = primaryPoint;

            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ConecastHits) != 0 ||
                                   (DebugVisualization & DebugVisualizerFlags.PrimaryHitPoint) != 0)
                DebugVisualizer.DrawPoint(primaryPoint, 0.0075f, Color.cyan);

            fov *= TargetAssistFactor; // a global modifier
            if (fov > 0f)
            {
                Ray primaryRay = new Ray(position, direction);
                var secondaryHit = new CustomHit();

                // We're going to gather up all secondary hits, and pick the closest one
                candidateRayHits.Clear();

                // add the primary into the mix.  We need to cast it as a secondary ray if it didn't already hit an element, otherwise it could have hit a non element while seconardary rays only hit elements.
                if (result > RaycastResult.Hit)
                {
                    // Already hit an elemnt, so use it
                    raycastHit.fromPrimary = true;
                    AddCandidateRayHit(result, ref raycastHit, primaryRay);
                }
                else
                {
                    // re-cast as a secondary ray to see if it hits an element instead.
                    result = Raycast(manipulator, position, direction, ref secondaryHit, filter, false /* primary */, true /* min dist */);
                    secondaryHit.fromPrimary = true;
                    AddCandidateRayHit(result, ref secondaryHit, primaryRay);
                }

                var lookAt = Quaternion.LookRotation(direction);

                // shoot secondary stochastic rays
                {
                    // cast secondary rays randomly within the fov.
                    // over the course of several frames you'll get good coverage, and then secondary lock on will track it from there.
                    // without lockon, this doesn't work so we require it
                    int secondaryRayCount = (int)Mathf.Lerp(MinStochasticRays, MaxStochasticRays, fov / MaxFOV);
                    for (int i = 0; i < secondaryRayCount; ++i)
                    {
                        var angle = UnityEngine.Random.Range(0f, Mathf.PI * 2f);
                        var radius = UnityEngine.Random.Range(0f, Mathf.Deg2Rad * fov / 2f);
                        var newDirection = new Vector3(radius * Mathf.Cos(angle), radius * Mathf.Sin(angle), 1f);
                        newDirection.Normalize();
                        result = Raycast(manipulator, position, lookAt * newDirection, ref secondaryHit, filter, false /* primary */, true /* min dist */);
                        AddCandidateRayHit(result, ref secondaryHit, primaryRay);
                    }
                }

                // Attempt Lock On
                if (manipulator.TargetTracking.Element != null &&
                    manipulator.TargetTracking.Element.gameObject.activeInHierarchy &&
                    manipulator.SupportedByTagMask(manipulator.TargetTracking.Element.ManipulatorMask))
                {
                    // Secondary Lock On helps track the previous target by 'locking on' the previous location
                    var targetCollider = manipulator.TargetTracking.Element.RawHitCollider;
                    if (targetCollider)
                    {
                        // The first attempt at lock on is to just take the closest point to the old target position
                        var previousTargetPosition = manipulator.TargetTransform.position;
                        var previousClosestPoint = GetClosestPoint(targetCollider, previousTargetPosition);
                        if (EnsureWithinCone(previousClosestPoint, position, lookAt, manipulator.MaxTargetDistance * 1.1f, fov * 1.25f))
                        {
                            // not technically a secondary ray, but we treat it as such so a closer secondary ray may take priority
                            var lockOnHit = new CustomHit()
                            {
                                collider = targetCollider,
                                distance = (previousClosestPoint - position).magnitude,
                                normal = manipulator.TargetTransform.forward,
                                point = previousClosestPoint,
                                fromPrimary = false,
                            };
                            if (GetClippedHit(manipulator, primaryRay, ref lockOnHit))
                            {
                                AddCandidateRayHit(RaycastResult.HitElement, ref lockOnHit, primaryRay);
                                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ConecastHits) != 0)
                                    DebugVisualizer.DrawPoint(previousTargetPosition, 0.0075f, Color.yellow);
                            }
                        }

                        // The next attempt at lock on is to find the closest point on the ray, and then take the closest point on the collider from that.
                        var pointOnManipulatorRay = Vector3.Project(previousTargetPosition - position, direction) + manipulator.transform.position;
                        var closestPoint = GetClosestPoint(targetCollider, pointOnManipulatorRay);
                        if (EnsureWithinCone(closestPoint, position, lookAt, manipulator.MaxTargetDistance * 1.1f, fov * 1.25f))
                        {
                            // not technically a secondary ray, but we treat it as such so a closer secondary ray may take priority
                            var lockOnHit2 = new CustomHit()
                            {
                                collider = targetCollider,
                                distance = (closestPoint - position).magnitude,
                                normal = manipulator.TargetTransform.forward,
                                point = closestPoint,
                                fromPrimary = false,
                            };
                            if (GetClippedHit(manipulator, primaryRay, ref lockOnHit2))
                            {
                                AddCandidateRayHit(RaycastResult.HitElement, ref lockOnHit2, primaryRay);
                                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ConecastHits) != 0)
                                    DebugVisualizer.DrawPoint(closestPoint, 0.0075f, Color.blue);
                            }
                        }
                    }
                }

                if (candidateRayHits.Count > 0)
                {
                    raycastHit = RankCandidateRayHits(candidateRayHits);
                    coneResult = raycastHit.fromPrimary ? ConecastResult.HitElementPrimary : ConecastResult.HitElementSecondary;
                    // see if we have a TargetAssistHint, and if so, try to ray cast to that point - otherwise use the existing hit.
                    var element = GetHitElement(raycastHit.collider);
                    var useHint = (TargetAssist & TargetAssistFlags.HintTransform) != 0;
                    var useButtonStrength = (TargetAssist & TargetAssistFlags.HintButtonStrength) != 0;
                    if (element && element.TargetAssistHint && useHint)
                    {
                        var hintFOVSlack = useButtonStrength ? 2f : 1.25f;
                        var hintDistanceSlack = useButtonStrength ? 1.3f : 1.1f;
                        if (EnsureWithinCone(element.TargetAssistHint.position, position, lookAt, manipulator.MaxTargetDistance * hintDistanceSlack, fov * hintFOVSlack))
                        {
                            var targetAssistHint = element.TargetAssistHint.position;
                            var skipTargetAssist = false;
                            if (useButtonStrength)
                            {
                                if (manipulator.ButtonStrength.Primary <= 0f) skipTargetAssist = true;
                                targetAssistHint = Vector3.Lerp(raycastHit.point, targetAssistHint, manipulator.ButtonStrength.Primary);
                            }

                            if (!skipTargetAssist)
                            {
                                var targetAssistHintResult = Raycast(manipulator, position, (targetAssistHint - position).normalized, ref secondaryHit, filter, true /* primary */, true /* min dist */);
                                if (targetAssistHintResult >= RaycastResult.HitElement)
                                {
                                    raycastHit = secondaryHit;
                                    coneResult = ConecastResult.HitElementSecondary;
                                }
                            }
                        }
                    }
                }

                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ConecastHits) != 0)
                {
                    candidateRayHits.ForEach((hit) => DebugVisualizer.DrawPoint(hit.point, 0.005f, Color.green));
                    if (coneResult != ConecastResult.Miss) DebugVisualizer.DrawPoint(raycastHit.point, 0.01f, Color.red);
                }
            }

            return coneResult;
        }

        public bool EnsureWithinCone(Vector3 point, Vector3 manipPosition, Quaternion lookAt, float maxDistance, float fov, bool debug = false)
        {
            var toPoint = point - manipPosition;
            var distance = toPoint.magnitude;
            var direction = distance > 0.0001f ? toPoint.normalized : Vector3.forward;
            var withinCone = distance < 0.01f || distance < maxDistance && Vector3.Angle(lookAt * Vector3.forward, direction) < fov / 2f;

            if (debug)
            {
                DebugVisualizer.DrawPoint(point, 0.01f, Color.black);
                DebugVisualizer.DrawPoint(manipPosition, 0.01f, Color.white);
                DebugVisualizer.DrawLine(manipPosition, manipPosition + direction * distance, Color.black);
                DebugVisualizer.DrawLine(manipPosition, manipPosition + lookAt * (Vector3.forward * distance), Color.white);
                DebugVisualizer.DrawText($"EnsureWithinCone ({withinCone}) angle: {Vector3.Angle(lookAt * Vector3.forward, direction)}");
            }
            return withinCone;
        }

        private CachedComponentList<ITargetRankingFactor> rankingFactors = new CachedComponentList<ITargetRankingFactor>();
        private TargetRankingData targetRankingData = new TargetRankingData();

        CustomHit RankCandidateRayHits(List<CustomHit> potentialHits)
        {
            var bestHit = potentialHits[0];
            var bestScore = float.MinValue;
            foreach (var hit in potentialHits)
            {
                var element = GetHitElement(hit.collider);
                if (element)
                {
                    float score = 0f;

                    targetRankingData.Hit = hit;
                    targetRankingData.Element = element;
                    targetRankingData.Area = element.EnableTargetAssist ? GetColliderArea(hit.collider) : 0f;

                    rankingFactors.Refresh(this);
                    foreach (var factor in rankingFactors)
                    {
                        score += factor.GetTargetRankingScore(targetRankingData);
                    }

                    if (score > bestScore)
                    {
                        bestScore = score;
                        bestHit = hit;
                    }
                }
            }
            return bestHit;
        }

        void AddCandidateRayHit(RaycastResult result, ref CustomHit raycastHit, Ray primary)
        {
            if (result >= RaycastResult.HitElement)
            {
                // if the primary ray hit something, limit secondary hits to a radius around that point
                raycastHit.distanceFromPrimaryRay = DistanceToRay(primary, raycastHit.point);
                candidateRayHits.Add(raycastHit);
            }
        }

        public static float DistanceToRay(Ray ray, Vector3 point)
        {
            // distance to the nearest point on the ray.  Not the distance of the ray origin to this nearest part (projection)
            return Vector3.Cross(ray.direction, point - ray.origin).magnitude;
        }

        public (int numColliders, Collider[] tempBuffer) OverlapSphere(Vector3 position, float radius, bool collideWithTriggers = false)
        {
            while (true)
            {
                var numColliders = Physics.OverlapSphereNonAlloc(position, radius, cachedColliderBuffer, ManipulatorLayerMask, collideWithTriggers ? QueryTriggerInteraction.Collide : QueryTriggerInteraction.Ignore);
                if (numColliders >= cachedColliderBuffer.Length)
                    cachedColliderBuffer = new Collider[cachedColliderBuffer.Length * 2]; // double and try again, should rarely happen
                else
                    return (numColliders, cachedColliderBuffer);
            }
        }

        public (int numHits, RaycastHit[] tempBuffer) RaycastAll(Vector3 position, Vector3 direction, float maxDistance, bool collideWithTriggers = false)
        {
            while (true)
            {
                var numHits = Physics.RaycastNonAlloc(position, direction, cachedRaycastBuffer, maxDistance, ManipulatorLayerMask, collideWithTriggers ? QueryTriggerInteraction.Collide : QueryTriggerInteraction.Ignore);
                if (numHits >= cachedRaycastBuffer.Length)
                    cachedRaycastBuffer = new RaycastHit[cachedRaycastBuffer.Length * 2]; // double and try again, should rarely happen
                else
                    return (numHits, cachedRaycastBuffer);
            }
        }

        public RaycastResult Raycast(Manipulator manipulator, Vector3 position, Vector3 direction, ref CustomHit raycastHit, Func<CustomHit, bool /*isPrimary*/, RaycastResult> filter, bool isPrimary, bool filterMinDistance)
        {
            if (filter == null) filter = IdentityRaycastFilter;
            var result = RaycastResult.Miss;
            raycastHit.distance = float.MaxValue;
            raycastHit.fromPrimary = isPrimary;

            cachedCustomHitList.Clear();

            var ray = new Ray(position, direction);

            // We raycast all colliders along the ray
            var (numHits, tempRaycastBuffer) = RaycastAll(position, direction, manipulator.MaxTargetDistance);
            for (int i = 0; i < numHits; ++i)
            {
                var hit = tempRaycastBuffer[i];
                if (hit.collider.GetComponent<ICustomCollider>() is ICustomCollider customCollider)
                {
                    // note: we can't combine this with the 'if' above, because we don't want to add any collisions if the custom collider misses
                    if (customCollider.Raycast(ray, out var rayCastHit, ManipulatorLayerMask/*, manipulator.MaxTargetDistance - we should consider adding this to the custom collider api */))
                    {
                        var customHit = new CustomHit(hit.collider, rayCastHit);
                        if (rayCastHit.distance <= manipulator.MaxTargetDistance && // don't trust custom colliders do the check on the outside
                            !IsRaycastHitClipped(manipulator, ref customHit, filterMinDistance))
                        {
                            cachedCustomHitList.Add(customHit);
                        }
                    }
                }
                else
                {
                    var customHit = new CustomHit(hit);
                    if (!IsRaycastHitClipped(manipulator, ref customHit, filterMinDistance))
                    {
                        cachedCustomHitList.Add(customHit);
                    }
                }
            }

            // Rays that start inside a collider do not return any hits in PhysX.  This could cause us to miss a collider
            // that we should be hitting.  To fix this we do an overlap a the ray start position and treat it like a zero distance hit.

            var radius = Mathf.Max(manipulator.Size / 2f, 0.005f);
            var (numColliders, tempColliderBuffer) = OverlapSphere(position, radius);
            for (int i = 0; i < numColliders; ++i)
            {
                var collider = tempColliderBuffer[i];
                if (cachedCustomHitList.Exists((c) => c.collider == collider)) continue; // we already hit this collider, so the origin check doesn't matter.

                var customCollider = collider.GetComponent<ICustomCollider>() as ICustomCollider;

                // if it's a custom collider it might hit the hull, but miss the custom collision
                if (customCollider != null)
                {
                    // note that this can't be combined with the 'if' above, because we don't want to add any colliders if it misses
                    if (customCollider.Raycast(ray, out var raycastHit2, ManipulatorLayerMask))
                    {
                        var customHit = new CustomHit(collider, raycastHit2);
                        if (raycastHit2.distance <= manipulator.MaxTargetDistance && // don't trust custom colliders do the check on the outside
                            !IsRaycastHitClipped(manipulator, ref customHit, filterMinDistance))
                        {
                            cachedCustomHitList.Add(customHit);
                        }
                    }
                }
                else
                {
                    var customHit = new CustomHit()
                    {
                        collider = collider,
                        distance = 0f,
                        normal = -direction,
                        point = position,
                    };

                    if (!IsRaycastHitClipped(manipulator, ref customHit, filterMinDistance))
                    {
                        cachedCustomHitList.Add(customHit);
                    }
                }
            }

            var debugRaycasts = DebugVisualizer && ((DebugVisualization & DebugVisualizerFlags.PrimaryRays) != 0 && isPrimary || (DebugVisualization & DebugVisualizerFlags.SecondaryRays) != 0 && !isPrimary);
            if (debugRaycasts) DebugVisualizer.DrawLine(position, position + direction * manipulator.MaxTargetDistance, Color.grey * 0.5f);

            cachedCustomHitList.Sort(cachedCustomHitDistanceComparison);
            foreach (var hit in cachedCustomHitList)
            {
                var thisResult = filter(hit, isPrimary);
                var winner = false;
                switch (thisResult)
                {
                    case RaycastResult.Miss:
                        // NOTE: thisResult is not preserved because it might stomp over HitAndContinue and
                        // result is already initialized to RaycastResult.Miss.
                        if (debugRaycasts) { var hit2 = hit; DebugVisualizer.DrawRay(position, hit2.point, Color.grey); }
                        if (debugRaycasts) DebugVisualizer.DrawText($"Raycast - Miss {hit.collider.gameObject.name}");
                        break; // the collision was rejected, so keep searching as if it never registered a collision
                    case RaycastResult.Hit:
                    case RaycastResult.HitElement:
                        result = thisResult;
                        raycastHit = hit;

                        if (debugRaycasts) DebugVisualizer.DrawText($"Raycast - Hit[Element] {hit.collider.gameObject.name}");
                        if (debugRaycasts) DebugVisualizer.DrawRay(position, raycastHit.point, thisResult == RaycastResult.Hit ? Color.red : Color.blue);
                        winner = true; // we found a winner, we can stop searching
                        break;
                    case RaycastResult.HitElementAndContinue:
                        result = thisResult;
                        raycastHit = hit; // save this so if there is no other Hit, this collision will be the result
                        if (debugRaycasts) DebugVisualizer.DrawText($"Raycast - HitElementAndContinue {hit.collider.gameObject.name}");
                        break; // we may have hit the hyster collider, but if the raw hit is coming next it's better to use that.
                }
                if (winner)
                    break;
            }

            if (debugRaycasts) DebugVisualizer.DrawText($"Raycast - rawPhysicsHits {cachedCustomHitList.Count}");
            if (debugRaycasts && result == RaycastResult.HitElementAndContinue) DebugVisualizer.DrawRay(position, raycastHit.point, Color.yellow);
            return result;
        }

        bool GetClippedHit(Manipulator manipulator, Ray primaryRay, ref CustomHit customHit)
        {
            var (element, _) = GetHitElement(manipulator, ref customHit);
            if (element)
            {
                var clipModel = GetClipModel(element);
                if (clipModel && clipModel.IsPointClipped(customHit.point))
                {
                    var point = customHit.point;
                    if (!clipModel.ClosestPoint(ref point)) return false; // might be fully clipped
                    customHit.point = point;
                    customHit.distance = Vector3.Distance(primaryRay.origin, point);
                }
            }
            return true;
        }

        bool IsRaycastHitClipped(Manipulator manipulator, ref CustomHit customHit, bool filterMinDistance)
        {
            // consider the min distance to be like a special near clipping plane
            if (filterMinDistance && customHit.distance < manipulator.MinTargetDistance)
            {
                return true;
            }

            var (element, _) = GetHitElement(manipulator, ref customHit);
            if (element)
            {
                var clipModel = GetClipModel(element);
                if (clipModel)
                {
                    return clipModel.IsPointClipped(customHit.point);
                }
            }
            return false;
        }

        static ClipModel GetClipModel(Element element)
        {
            // TODO: this is apparently significantly slower - why?  It should just be a wrapper around GetComponentInParent
            //return Depend.OnComponent<ClipModel>(element, "ClipModel", null, DependFlags.Ancestor | DependFlags.Sibling | DependFlags.Optional);
            return element.GetComponentInParent<ClipModel>();
        }

        Element FindBestCollisionElement(Manipulator manipulator, ManipulatorElementTracking tracking, DebugVisualizerFlags debuggingFlag)
        {
            var debugRanking = DebugVisualizer && (DebugVisualization & debuggingFlag) != 0 && IncludeGazeExtras(manipulator);
            List<(Element element, float score)> rankedElementForDebugging = null;
            if (debugRanking) rankedElementForDebugging = new List<(Element, float)>(); // allocates, but only if debugging

            Element bestElement = null;
            float bestElementScore = -1f;

            foreach (var kvp in tracking.CollisionInfo)
            {
                var element = kvp.Key;
                var info = kvp.Value;
                var route = InputRouter.GetBubbleRoute(element);
                var area = GetColliderArea(element.HitCollider);

                // prioritize collision depth, tree depth, distance from target, and element area
                var score = (float)info.Depth * 100f + route.Length + Mathf.Clamp01(0.99f - info.DistanceToTargetPoint / 0.1f) + Mathf.Clamp01(0.09f - area / (0.2f * 0.2f * 0.2f) / 10f);
                if (debugRanking)
                {
                    rankedElementForDebugging.Add((element, score));
                }
                if (score >= bestElementScore)
                {
                    bestElement = element;
                    bestElementScore = score;
                }
            }

            if (debugRanking && rankedElementForDebugging.Count > 0)
            {
                DebugVisualizer.DrawText($"Input Router Ranking for {manipulator}");
                DebugVisualizer.DrawText("{");

                foreach (var item in from item in rankedElementForDebugging orderby item.score descending select item)
                {
                    DebugVisualizer.DrawText($"  {item.element}: {item.score:F3}");
                }
                DebugVisualizer.DrawText("}");
            }

            return bestElement;
        }

        bool IncludeGazeExtras(Manipulator manipulator) => !manipulator.HasAllTags(ManipulatorTags.Gaze) || DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.GazeExtras) != 0;

        float GetColliderArea(Collider collider)
        {
            if (!collider) return float.MaxValue;
            var size = collider.bounds.size;
            return size.x * size.y * size.z;
        }

        void TrackElementInfo(Manipulator manipulator, ManipulatorElementTracking tracking, Collider collider, float distance)
        {
            var go = collider.gameObject;
            var element = collider.GetComponentInParent<Element>();
            if (element != null && manipulator.SupportedByTagMask(element.ManipulatorMask))
            {
                var debugCollisions = DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ManipulatorCollisions) != 0 && IncludeGazeExtras(manipulator);
                if (debugCollisions) DebugVisualizer.DrawText($"Collision for {manipulator} => {collider.gameObject}");

                var depth = element.HitCollider == collider ? ElementCollisionDepth.Hit :
                            element.HoverCollider == collider ? ElementCollisionDepth.Hover :
                            element.ProximityCollider == collider ? ElementCollisionDepth.Proximity :
                                                                    ElementCollisionDepth.None;

                if (depth != ElementCollisionDepth.None)
                {
                    // update the depth if it's deeper than what we already have
                    ElementCollisionInfo existingInfo;
                    if (!tracking.CollisionInfo.TryGetValue(element, out existingInfo))
                    {
                        tracking.CollisionInfo[element] = new ElementCollisionInfo()
                        {
                            Element = element,
                            Depth = depth,
                            DistanceToTargetPoint = distance,
                        };
                    }
                    else if (depth > existingInfo.Depth)
                    {
                        existingInfo.Depth = depth;
                        existingInfo.DistanceToTargetPoint = distance;
                    }
                }
            }
        }

        void SendManipulatorEvents(Manipulator manipulator, ElementCollisionDepth depth, Element[] targetElementRoute)
        {
            var oldButtons = manipulator.OldButtons;
            var newButtons = manipulator.GetPressedButtons();

            var changedButtons = oldButtons ^ newButtons;
            var downButtons = newButtons & changedButtons;
            var upButtons = oldButtons & changedButtons;

            var debugButtons = (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Buttons) != 0);

            // DebugVisualizer.DrawText($"Button State: {manipulator} {newButtons}");
            if (debugButtons && changedButtons != ManipulatorButtons.None) DebugVisualizer.NotifyText($"Button Change: {manipulator} Changed: { changedButtons} Down: { downButtons} Up: { upButtons}");

            if ((downButtons & ManipulatorButtons.Primary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Primary, false, targetElementRoute, (e, a) => e.OnManipulatorDown(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorDown (Primary): {manipulator} => {targetElementRoute[0]}");
            }
            if ((downButtons & ManipulatorButtons.Secondary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Secondary, false, targetElementRoute, (e, a) => e.OnManipulatorDown(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorDown  (Secondary): {manipulator} => {targetElementRoute[0]}");
            }
            if ((downButtons & ManipulatorButtons.Tertiary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Tertiary, false, targetElementRoute, (e, a) => e.OnManipulatorDown(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorDown  (Tertiary): {manipulator} => {targetElementRoute[0]}");
            }

            // you can only capture moves if a button is down
            if (newButtons != ManipulatorButtons.None)
            {
                // capturable moves have to choose a sinble button so we go with the 'highest'
                var highestButton = (newButtons & ManipulatorButtons.Primary) != 0 ? ManipulatorButton.Primary :
                                    (newButtons & ManipulatorButtons.Secondary) != 0 ? ManipulatorButton.Secondary : ManipulatorButton.Tertiary;

                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, highestButton, false, targetElementRoute, (e, a) => e.OnManipulatorMove(a));
            }
            else
                InputRouter.RouteEvent(targetElementRoute, new ManipulationEventArgs(targetElementRoute[0], manipulator, depth, ManipulatorButton.None), (IManipulatorEventHandler e, ManipulationEventArgs a) => e.OnManipulatorMove(a));

            if ((DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Moves) != 0) && targetElementRoute.Length > 0) DebugVisualizer.DrawText($"OnManipulatorMove: {manipulator} => {targetElementRoute[0]} {depth}");
            if (manipulator.HasAllTags(ManipulatorTags.Poke) && manipulator.IsCaptured)
            {
                // pokes are handled specially - we check to see if the manipulator has retracted compared to the capture plane, if so release capture
                var capture = manipulator.Device.Captured;
                if (capture.TargetHitPlane.GetSide(capture.Target.transform.InverseTransformPoint(manipulator.transform.position)))
                {
                    ReleaseCapture(manipulator);
                    if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.PokeRelease) != 0)
                        DebugVisualizer.NotifyText($"{manipulator} released poke capture.");
                }
            }

            if ((upButtons & ManipulatorButtons.Tertiary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Tertiary, true, targetElementRoute, (e, a) => e.OnManipulatorUp(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorUp (Tertiary): {manipulator} => {targetElementRoute[0]}");
            }
            if ((upButtons & ManipulatorButtons.Secondary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Secondary, true, targetElementRoute, (e, a) => e.OnManipulatorUp(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorUp (Secondary): {manipulator} => {targetElementRoute[0]}");
            }
            if ((upButtons & ManipulatorButtons.Primary) != ManipulatorButtons.None)
            {
                RouteCapturableEvent<IManipulatorEventHandler>(manipulator, depth, ManipulatorButton.Primary, true, targetElementRoute, (e, a) => e.OnManipulatorUp(a));
                if (debugButtons && targetElementRoute.Length > 0) DebugVisualizer.NotifyText($"OnManipulatorUp (Primary): {manipulator} => {targetElementRoute[0]}");
            }
        }

        void RouteCapturableEvent<T>(Manipulator manipulator, ElementCollisionDepth depth, ManipulatorButton button, bool isButtonUp, Element[] route, Action<T, ManipulationEventArgs> action)
        {
            if (route == null || route.Length == 0) return;
            var eventArgs = new ManipulationEventArgs(route[0], manipulator, depth, button);
            eventArgs.CanCapture = !manipulator.IsCaptured;
            InputRouter.RouteEvent(route, eventArgs, action);
            var device = manipulator.Device;
            if (eventArgs.CanCapture && !isButtonUp && eventArgs.RequestedCaptureTarget != null && depth >= ElementCollisionDepth.Hover && manipulator.Device.Captured.Manipulator == null)
            {
                AcquireCapture(manipulator, depth, button, eventArgs.RequestedCaptureTarget);
            }

            if (isButtonUp && manipulator.IsCaptured && device.Captured.Button == button)
            {
                ReleaseCapture(manipulator);
                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Captures) != 0) DebugVisualizer.NotifyText($"Auto-release from Button: {manipulator} => {manipulator.CapturedBy}");
            }
        }

        void AcquireCapture(Manipulator manipulator, ElementCollisionDepth depth, ManipulatorButton button, Element captureTarget)
        {
            var device = manipulator.Device;
            device.Captured.Manipulator = manipulator;
            device.Captured.Button = button;
            device.Captured.Target = captureTarget;
            var localNormal = captureTarget.CursorOrientation == CursorOrientation.LocalNegativeZ ? Vector3.back : captureTarget.transform.InverseTransformDirection(-manipulator.transform.forward);
            var worldPoint = manipulator.TargetTransform.position;
            //if (captureTarget.HitCollider) worldPoint = captureTarget.HitCollider.ClosestPoint(worldPoint);
            worldPoint = worldPoint + captureTarget.transform.TransformDirection(localNormal) * PokeHysteresis; // offset in world space to avoid object scaling
            var localWorld = captureTarget.transform.InverseTransformPoint(worldPoint);
            device.Captured.TargetHitPlane = new Plane(localNormal, localWorld);
            device.Captured.CollisionDepth = depth;
            var targetVector = manipulator.TargetTransform.position - manipulator.transform.position;
            device.Captured.TargetDistance = targetVector.magnitude;
            device.Captured.TargetRayOffset = FuncMath.DiffQ(Quaternion.LookRotation(targetVector.normalized, manipulator.transform.up), manipulator.transform.rotation);
            device.Captured.CursorRotationOffset = Quaternion.Inverse(manipulator.transform.rotation) * manipulator.TargetTransform.rotation;
            device.Captured.OriginAnchor.SetPositionAndRotation(manipulator.transform.position, manipulator.transform.rotation);
            InputRouter.BubbleEvent(new ManipulationEventArgs(device.Captured.Target, manipulator, depth, button), (ICaptureHandler e, ManipulationEventArgs a) => e.OnGotCapture(a));
            AcquiredCapture?.Invoke(manipulator);

            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Captures) != 0) DebugVisualizer.NotifyText($"Acquired Capture: {manipulator} => {captureTarget}");
        }


        public void TransferCapture(Manipulator manipulator, Element captureTarget)
        {
            var device = manipulator.Device;
            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Captures) != 0) DebugVisualizer.NotifyText($"Transfering Capture: {device.Captured.Manipulator} => {manipulator} for {captureTarget}");
            var depth = device.Captured.CollisionDepth;
            var button = device.Captured.Button;
            ReleaseCapture(device.Captured.Manipulator);
            AcquireCapture(manipulator, depth, button, captureTarget);
        }

        public void ReleaseCapture(Manipulator manipulator)
        {
            // note we cant check IsCaptured because it returns false if the target is destroyed.
            // if (!manipulator.IsCaptured) return;
            if (manipulator.Device.Captured.Manipulator != manipulator) return;
            ReleasingCapture?.Invoke(manipulator);

            var target = manipulator.CapturedBy;
            var device = manipulator.Device;
            var button = device.Captured.Button;
            var depth = device.Captured.CollisionDepth;
            device.Captured.Button = ManipulatorButton.None;
            device.Captured.Target = null;
            device.Captured.Manipulator = null;
            device.Captured.CollisionDepth = ElementCollisionDepth.None;
            device.Captured.TargetDistance = 0f;

            if (target == null) return;
            InputRouter.BubbleEvent(new ManipulationEventArgs(target, manipulator, depth, button), (ICaptureHandler e, ManipulationEventArgs a) => e.OnLostCapture(a));

            if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Captures) != 0) DebugVisualizer.NotifyText($"Released Capture: {manipulator} => {target}");
        }

        void SendGazeEvents(Element[] route, Manipulator manipulator, ElementCollisionDepth oldDepth, ElementCollisionDepth curDepth)
        {
            if (route == null || route.Length == 0) return;
            var eventArgs = new ManipulationEventArgs(route[0], manipulator, curDepth, ManipulatorButton.None);
            var debugCollision = (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.GazeEvents) != 0);
            if (oldDepth < ElementCollisionDepth.Hit && curDepth >= ElementCollisionDepth.Hit)
            {
                InputRouter.RouteEvent(route, eventArgs, (IGazeHandler e, ManipulationEventArgs a) => e.OnGazeEnter(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnGazeEnter: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth >= ElementCollisionDepth.Hit && curDepth < ElementCollisionDepth.Hit)
            {
                InputRouter.RouteEvent(route, eventArgs, (IGazeHandler e, ManipulationEventArgs a) => e.OnGazeExit(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnGazeExit: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
        }

        void SendCollisionEvents(Element[] route, Manipulator manipulator, ElementCollisionDepth oldDepth, ElementCollisionDepth curDepth)
        {
            if (route == null || route.Length == 0) return;
            var eventArgs = new ManipulationEventArgs(route[0], manipulator, curDepth, ManipulatorButton.None);
            var debugCollision = (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.ElementCollisions) != 0);
            if (oldDepth < ElementCollisionDepth.Proximity && curDepth >= ElementCollisionDepth.Proximity)
            {
                InputRouter.RouteEvent(route, eventArgs, (IProximityHandler e, ManipulationEventArgs a) => e.OnProximityEnter(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnProximityEnter: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth < ElementCollisionDepth.Hover && curDepth >= ElementCollisionDepth.Hover)
            {
                InputRouter.RouteEvent(route, eventArgs, (IHoverHandler e, ManipulationEventArgs a) => e.OnHoverEnter(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnHoverEnter: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth < ElementCollisionDepth.Hit && curDepth >= ElementCollisionDepth.Hit)
            {
                InputRouter.RouteEvent(route, eventArgs, (IHitHandler e, ManipulationEventArgs a) => e.OnHitEnter(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnHitEnter: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth >= ElementCollisionDepth.Hit && curDepth < ElementCollisionDepth.Hit)
            {
                InputRouter.RouteEvent(route, eventArgs, (IHitHandler e, ManipulationEventArgs a) => e.OnHitExit(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnHitExit: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth >= ElementCollisionDepth.Hover && curDepth < ElementCollisionDepth.Hover)
            {
                InputRouter.RouteEvent(route, eventArgs, (IHoverHandler e, ManipulationEventArgs a) => e.OnHoverExit(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnHoverExit: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
            if (oldDepth >= ElementCollisionDepth.Proximity && curDepth < ElementCollisionDepth.Proximity)
            {
                InputRouter.RouteEvent(route, eventArgs, (IProximityHandler e, ManipulationEventArgs a) => e.OnProximityExit(a));
                if (debugCollision) DebugVisualizer.NotifyText($"OnProximityExit: {manipulator} => {route[0]}", DebugText.Center, 1f);
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(InteractionManager))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<InteractionManager> { }
#endif
    }
}

using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using System;
#pragma warning disable CS0252 // Possible unintended reference comparison; left hand side needs cast

namespace ITK
{
    public enum CursorOrientation
    {
        LocalNegativeZ,
        SurfaceNormal,
        RayOrigin,
    }

    [AddComponentMenu("ITK/Core/Element")]
    [InspectorHelp("The minimum component needed to support interactions in ITK.",
                   "Element defines collision volumes, and is needed to receive ITK events.\n\n" +
                   "All of the core collision and manipulator events are exposed on Element.")]
    public class Element : DependBehavior,
                           IManipulatorEventHandler,
                           IProximityHandler,
                           IHoverHandler,
                           IHitHandler,
                           IGazeHandler,
                           IFocusHandler,
                           ICaptureHandler,
                           ICommandValidator
    {
        [Depend] public InputRouter InputRouter;
        [Depend] public FocusManager FocusManager;
        [Depend] public CommandManager CommandManager;

        [SerializeField][Group(InspectorGroups.Colliders)]
        [Tooltip("Proximity represents the largest volume where this element may receive events from a manipulator.  In Proximity, you typically wouldn't interact, but may show some visual affordances.")]
        Collider proximityCollider = null;
        [SerializeField][Group(InspectorGroups.Colliders)]
        Collider proximityHysteresisCollider = null; //FIXME: this isn't the best way to deal with hysteresis, but it works for now.
        public Collider ProximityCollider { get { return HasManipulatorsInProximity ? (proximityHysteresisCollider == null || !proximityHysteresisCollider.enabled ? proximityCollider : proximityHysteresisCollider) : proximityCollider; } }
        public Collider RawProximityCollider { get => proximityCollider; set => proximityCollider = value; }
        public Collider RawProximityHysteresisCollider { get => proximityHysteresisCollider; set => proximityHysteresisCollider = value; }

        [SerializeField][Group(InspectorGroups.Colliders)]

        [Tooltip("Hover represents the volume typically in front of an element where you may be able to interact without touching the element itself.")]
        Collider hoverCollider = null;
        [SerializeField][Group(InspectorGroups.Colliders)]
        Collider hoverHysteresisCollider = null; //FIXME: this isn't the best way to deal with hysteresis, but it works for now.
        public Collider HoverCollider => HasManipulatorsInHover ? (hoverHysteresisCollider == null || !hoverHysteresisCollider.enabled ? hoverCollider : hoverHysteresisCollider) : hoverCollider;
        public Collider RawHoverCollider { get => hoverCollider; set => hoverCollider = value; }
        public Collider RawHoverHysteresisCollider { get => hoverHysteresisCollider; set => hoverHysteresisCollider = value; }

        [SerializeField][Group(InspectorGroups.Colliders)]
        [Tooltip("Hit represents the physical volume where manipulators will collide with this element.")]
        Collider hitCollider = null;
        [SerializeField][Group(InspectorGroups.Colliders)]
        Collider hitHysteresisCollider = null; //FIXME: this isn't the best way to deal with hysteresis, but it works for now.
        public Collider HitCollider => HasManipulatorsInHit ? (hitHysteresisCollider == null || !hitHysteresisCollider.enabled ? hitCollider : hitHysteresisCollider) : hitCollider;
        public Collider RawHitCollider { get => hitCollider; set => hitCollider = value; }
        public Collider RawHitHysteresisCollider { get => hitHysteresisCollider; set => hitHysteresisCollider = value; }

        public CursorOrientation CursorOrientation = CursorOrientation.LocalNegativeZ;
        [Group(InspectorGroups.TargetAssist)]
        [Tooltip("If true, manipulators with non-zero FOV will try to latch on this element.")]
        public bool EnableTargetAssist = false;
        [Group(InspectorGroups.TargetAssist)]
        [Tooltip("If not null, Target Assist will attempt to target this point.")]
        public Transform TargetAssistHint;

        // All Elements intersecting a collider receive these events. They don't bubble
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent ProximityEnter;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent ProximityExit;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent HoverEnter;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent HoverExit;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent HitEnter;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent HitExit;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent GazeEnter;
        [Group(InspectorGroups.CollisionEvents)] public ManipulationEvent GazeExit;

        // These events are only sent to the one 'target Element' for each manipulator.  They bubble up the Element tree.
        [Group(InspectorGroups.ManipulatorEvents)] public ManipulationEvent ManipulatorDown;
        [Group(InspectorGroups.ManipulatorEvents)] public ManipulationEvent ManipulatorMove;
        [Group(InspectorGroups.ManipulatorEvents)] public ManipulationEvent ManipulatorUp;

        [Group(InspectorGroups.CaptureEvents)] public ITKEvent GotCapture = null;
        [Group(InspectorGroups.CaptureEvents)] public ITKEvent LostCapture = null;

        [Group(InspectorGroups.FocusEvents)] public ITKEvent GotFocus= null;
        [Group(InspectorGroups.FocusEvents)] public ITKEvent LostFocus = null;

        [HideInInspector]
        [NonSerialized]
        public bool IsAwake = false;

        [Flags]
        public enum DebugVisualizerFlags
        {
            None = 0,
            CollisionEventVisuals = 1 << 0,
            CollisionEventText = 1 << 1,
            GazeEvents = 1 << 2,
            ManipulatorButtonText = 1 << 3,
            ManipulatorButtonVisuals = 1 << 4,
            ManipulatorMoveText = 1 << 5,
            ManipulatorMoveVisuals = 1 << 6,
            Capture = 1 << 7,
            Focus = 1 << 8,
            Commands = 1 << 9,
        }
        [EnumFlag]
        [Group(InspectorGroups.Debugging)]
        public DebugVisualizerFlags DebugVisualization;

        DebugVisualizer debugVisualizer; // not public Depend, delay-load it since it's rare.

        protected DebugVisualizer EnsureDebugVisualizer()
        {
            if (!debugVisualizer)
            {
                debugVisualizer = Depend.OnComponent<DebugVisualizer>(this, nameof(debugVisualizer), null);
            }
            return debugVisualizer;
        }

        protected override void Awake()
        {
            base.Awake();
            ManipulatorsInProximity = new List<Manipulator>();
            ManipulatorsInHover = new List<Manipulator>();
            ManipulatorsInHit = new List<Manipulator>();
            ManipulatorsInGaze = new List<Manipulator>();

            IsAwake = true;
        }

        [EnumFlag]
        public ManipulatorTags ManipulatorMask = ManipulatorTags.All;

        [HideInInspector] public List<Manipulator> ManipulatorsInProximity;
        [HideInInspector] public List<Manipulator> ManipulatorsInHover;
        [HideInInspector] public List<Manipulator> ManipulatorsInHit;
        [HideInInspector] public List<Manipulator> ManipulatorsInGaze;

        bool hasManipulatorsInProximity = false;
        public bool HasManipulatorsInProximity
        {
            get => hasManipulatorsInProximity;
            set
            {
                if (hasManipulatorsInProximity != value)
                {
                    var oldValue = hasManipulatorsInProximity;
                    hasManipulatorsInProximity = value;
                    var eventArgs = new ITKChangedEventArgs<bool>(this, oldValue, value);
                    if (Application.isPlaying) InputRouter.BubbleEvent(eventArgs, (IProximityChangedHandler h, ITKChangedEventArgs<bool> e) => h.OnProximityChanged(e));
                }
            }
        }

        bool hasManipulatorsInHover = false;
        public bool HasManipulatorsInHover
        {
            get => hasManipulatorsInHover;
            set
            {
                if (hasManipulatorsInHover != value)
                {
                    var oldValue = hasManipulatorsInHover;
                    hasManipulatorsInHover = value;
                    var eventArgs = new ITKChangedEventArgs<bool>(this, oldValue, value);
                    if (Application.isPlaying) InputRouter.BubbleEvent(eventArgs, (IHoverChangedHandler h, ITKChangedEventArgs<bool> e) => h.OnHoverChanged(e));
                }
            }
        }

        bool hasManipulatorsInHit = false;
        public bool HasManipulatorsInHit
        {
            get => hasManipulatorsInHit;
            set
            {
                if (hasManipulatorsInHit != value)
                {
                    var oldValue = hasManipulatorsInHit;
                    hasManipulatorsInHit = value;
                    var eventArgs = new ITKChangedEventArgs<bool>(this, oldValue, value);
                    if (Application.isPlaying) InputRouter.BubbleEvent(eventArgs, (IHitChangedHandler h, ITKChangedEventArgs<bool> e) => h.OnHitChanged(e));
                }
            }
        }

        bool hasManipulatorsInGaze = false;
        public bool HasManipulatorsInGaze
        {
            get => hasManipulatorsInGaze;
            set
            {
                if (hasManipulatorsInGaze != value)
                {
                    var oldValue = hasManipulatorsInGaze;
                    hasManipulatorsInGaze = value;
                    var eventArgs = new ITKChangedEventArgs<bool>(this, oldValue, value);
                    if (Application.isPlaying) InputRouter.BubbleEvent(eventArgs, (IGazeChangedHandler h, ITKChangedEventArgs<bool> e) => h.OnGazeChanged(e));
                }
            }
        }

        public virtual void OnProximityEnter(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInProximity.Add(eventArgs.Manipulator);
                HasManipulatorsInProximity = ManipulatorsInProximity.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnProximityEnter)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.yellow);

                ProximityEnter?.Invoke(eventArgs);
            }
        }

        public virtual void OnProximityExit(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInProximity.Remove(eventArgs.Manipulator);
                HasManipulatorsInProximity = ManipulatorsInProximity.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnProximityExit)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.magenta);

                ProximityExit?.Invoke(eventArgs);
            }
        }

        public virtual void OnHoverEnter(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInHover.Add(eventArgs.Manipulator);
                HasManipulatorsInHover = ManipulatorsInHover.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnHoverEnter)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.cyan);

                HoverEnter?.Invoke(eventArgs);
            }

        }

        public virtual void OnHoverExit(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInHover.Remove(eventArgs.Manipulator);
                HasManipulatorsInHover = ManipulatorsInHover.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnHoverExit)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.blue);

                HoverExit?.Invoke(eventArgs);
            }
        }

        public virtual void OnHitEnter(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInHit.Add(eventArgs.Manipulator);
                HasManipulatorsInHit = ManipulatorsInHit.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnHitEnter)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.green);


                HitEnter?.Invoke(eventArgs);
            }
        }

        public virtual void OnHitExit(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInHit.Remove(eventArgs.Manipulator);
                HasManipulatorsInHit = ManipulatorsInHit.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnHitExit)}", DebugText.Center, 1f);

                if ((DebugVisualization & DebugVisualizerFlags.CollisionEventVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.grey);

                HitExit?.Invoke(eventArgs);
            }
        }

        public virtual void OnGazeEnter(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInGaze.Add(eventArgs.Manipulator);
                HasManipulatorsInGaze = ManipulatorsInGaze.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.GazeEvents) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnGazeEnter)}", DebugText.Center, 1f);
                GazeEnter?.Invoke(eventArgs);
            }
        }

        public virtual void OnGazeExit(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                ManipulatorsInGaze.Remove(eventArgs.Manipulator);
                HasManipulatorsInGaze = ManipulatorsInGaze.Count > 0;

                if ((DebugVisualization & DebugVisualizerFlags.GazeEvents) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnGazeExit)}", DebugText.Center, 1f);
                GazeExit?.Invoke(eventArgs);
            }
        }

        public virtual void OnManipulatorDown(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorButtonText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnManipulatorDown)}", DebugText.Center, 1);
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorButtonVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.blue);

                ManipulatorDown?.Invoke(eventArgs);
            }
        }

        public virtual void OnManipulatorMove(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorMoveText) != 0)
                    EnsureDebugVisualizer().DrawText($"{eventArgs.Manipulator} => {this}: {nameof(OnManipulatorMove)}", DebugText.Center);
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorMoveVisuals) != 0)
                    EnsureDebugVisualizer().DrawPoint(eventArgs.Manipulator.TargetTransform.position, 0.015f, Color.green);

                ManipulatorMove?.Invoke(eventArgs);
            }
        }

        public virtual void OnManipulatorUp(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorButtonText) != 0)
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnManipulatorUp)}", DebugText.Center, 1);
                if ((DebugVisualization & DebugVisualizerFlags.ManipulatorButtonVisuals) != 0)
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.red);

                ManipulatorUp?.Invoke(eventArgs);
            }
        }

        public virtual void OnGotCapture(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.Capture) != 0)
                {
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnGotCapture)}", DebugText.Center, 1);
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.red);
                }
                GotCapture?.Invoke(eventArgs);
            }
        }

        public virtual void OnLostCapture(ManipulationEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.Capture) != 0)
                {
                    EnsureDebugVisualizer().NotifyText($"{eventArgs.Manipulator} => {this}: {nameof(OnLostCapture)}", DebugText.Center, 1);
                    EnsureDebugVisualizer().NotifyPoint(eventArgs.Manipulator.TargetTransform.position, 0.01f, Color.red);
                }
                LostCapture?.Invoke(eventArgs);
            }
        }

        public virtual void OnGotFocus(FocusChangedEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.Focus) != 0)
                {
                    EnsureDebugVisualizer().NotifyText($"{this}: {nameof(OnGotFocus)}", DebugText.Center, 1);
                }
                GotFocus?.Invoke(eventArgs);
            }
        }

        public virtual void OnLostFocus(FocusLostEventArgs eventArgs)
        {
            if (eventArgs.Target == this)
            {
                if ((DebugVisualization & DebugVisualizerFlags.Focus) != 0)
                {
                    EnsureDebugVisualizer().NotifyText($"{this}: {nameof(OnLostFocus)}", DebugText.Center, 1);
                }
                LostFocus?.Invoke(eventArgs);
            }
        }

        public void Focus()
        {
            // TODO: guard against not-awake
            FocusManager.SetFocus(this);
        }

        [InspectorAction]
        public void RefreshCommandValidators()
        {
            if (CommandValidators == null)
                CommandValidators = new List<ICommandValidator>();
            else
                CommandValidators.Clear();

            var allHandlers = gameObject.GetComponents<ICommandValidator>();
            foreach (var handler in allHandlers)
            {
                if (handler != this)
                    CommandValidators.Add(handler);
            }
        }
        private List<ICommandValidator> CommandValidators;
        public bool CanHandleCommand(ITKCommand command)
        {
            if (CommandValidators == null)
                RefreshCommandValidators();

            foreach (var handler in CommandValidators)
            {
                if (handler.CanHandleCommand(command))
                    return true;
            }
            return false;
        }

        [InspectorProperty]
        public FocusScope FocusScope => FocusManager ? FocusManager.GetScope(gameObject) : null;


#if UNITY_EDITOR
        [CustomEditor(typeof(Element))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Element> {}

#endif
    }
}

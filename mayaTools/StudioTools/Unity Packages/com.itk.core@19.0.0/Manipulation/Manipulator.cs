using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Flags]
    public enum InteractionDistance
    {
        NearField = 1 << 0, // within arms reach
        MidField = 1 << 1, // just outside arms reach
        FarField = 1 << 2, // across the room
    }

    [Serializable]
    public class ManipulatorButtonStrength
    {
        public float Primary = 0f;
        public float Secondary = 0f;
        public float Tertiary = 0f;

        public float FromButton(ManipulatorButton button)
        {
            switch (button)
            {
                case ManipulatorButton.Primary:
                    return Primary;
                case ManipulatorButton.Secondary:
                    return Secondary;
                case ManipulatorButton.Tertiary:
                    return Tertiary;
                default:
                    return 0f;
            }
        }
    }

    public class ManipulatorElementTracking
    {
        public Transform Transform;
        public Element Element;
        public Dictionary<Element, ElementCollisionInfo> OldCollisionInfo = new Dictionary<Element, ElementCollisionInfo>();
        public Dictionary<Element, ElementCollisionInfo> CollisionInfo = new Dictionary<Element, ElementCollisionInfo>();
    }

    [Serializable]
    public class ManipulatorButtonActions
    {
        public ManipulatorActions Primary = 0f;
        public ManipulatorActions Secondary = 0f;
        public ManipulatorActions Tertiary = 0f;

        public ManipulatorActions FromButton(ManipulatorButton button)
        {
            switch (button)
            {
                case ManipulatorButton.Primary:
                    return Primary;
                case ManipulatorButton.Secondary:
                    return Secondary;
                case ManipulatorButton.Tertiary:
                    return Tertiary;
                default:
                    return 0f;
            }
        }

        public ManipulatorActions ToActions(ManipulatorAction action)
        {
            switch (action)
            {
                case ManipulatorAction.None:
                    return ManipulatorActions.None;
                case ManipulatorAction.Press:
                    return ManipulatorActions.Press;
                case ManipulatorAction.Grab:
                    return ManipulatorActions.Grab;
                default:
                    throw new Exception("Unknown action");
            }
        }
    }

    [AddComponentMenu("ITK/Core/Manipulator")]
    [InspectorHelp("A Manipulator is input mechanism that Devices use to send input to Elements",
                   "Manipulators are made up of an origin and target transform, along with button strength, casting mode.\n\n" +
                   "They can be used for ray casting, poking, and pinching.  Devices typically have on or more Manipulators.")]
    public class Manipulator : DependBehavior
    {
        public InteractionDistance InteractionDistance = (InteractionDistance)(-1); // All

        [Depend(Flags = DependFlags.Ancestor | DependFlags.Sibling)] public Device Device;
        [Depend] public InteractionManager InteractionManager;

        [Group(InspectorGroups.Parts)]
        [Tooltip("TargetTransform is positioned by the InteractionManager after determining collision detection." +
                 " It corresponds to the point where the ray collides and is orientated according to Element.CursorOrientation.")]
        public Transform TargetTransform;

        [EnumFlag]
        [Tooltip("This is a hit to say which of the buttons are supported by this device.  Some devices may only have a Primary button, for example.")]
        [Group(InspectorGroups.Buttons)] public ManipulatorButtons SupportedButtons = ManipulatorButtons.Primary;

        [Tooltip("How 'pressed' is each logical button?")]
        [Group(InspectorGroups.Buttons)] public ManipulatorButtonStrength ButtonStrength = new ManipulatorButtonStrength();
        [Tooltip("How do the logical buttons map to actions?")]
        [Group(InspectorGroups.Buttons)] public ManipulatorButtonActions ButtonActions = new ManipulatorButtonActions();

        /// <summary>
        /// The point the primary ray hits
        /// </summary>
        [NonSerialized]
        public Vector3 PrimaryHitPoint;

        public override string ToString() => $"{Device?.name}/{name}";

        [HideInInspector]
        public ManipulatorButtons OldButtons = ManipulatorButtons.None;

        public (ManipulatorButton button, float strength) GetActionStrength(ManipulatorAction action)
        {
            var maxStrength = 0.0f;
            var button = ManipulatorButton.None;
            if (HasAction(ManipulatorButton.Primary, action) && ButtonStrength.Primary > maxStrength)
            {
                maxStrength = ButtonStrength.Primary;
                button = ManipulatorButton.Primary;
            }
            if (HasAction(ManipulatorButton.Secondary, action) && ButtonStrength.Secondary > maxStrength)
            {
                maxStrength = ButtonStrength.Secondary;
                button = ManipulatorButton.Secondary;
            }
            if (HasAction(ManipulatorButton.Tertiary, action) && ButtonStrength.Tertiary > maxStrength)
            {
                maxStrength = ButtonStrength.Tertiary;
                button = ManipulatorButton.Tertiary;
            }
            return (button, maxStrength);
        }

        public ManipulatorButtons GetPressedButtons()
        {
            ManipulatorButtons pressed = ManipulatorButtons.None;
            if (IsButtonPressed(ManipulatorButton.Primary)) pressed |= ManipulatorButtons.Primary;
            if (IsButtonPressed(ManipulatorButton.Secondary)) pressed |= ManipulatorButtons.Secondary;
            if (IsButtonPressed(ManipulatorButton.Tertiary)) pressed |= ManipulatorButtons.Tertiary;
            return pressed;
        }

        public bool HasAction(ManipulatorButton button, ManipulatorAction action)
        {
            return action == ManipulatorAction.None || (ButtonActions.FromButton(button) & ButtonActions.ToActions(action)) != 0;
        }

        public bool IsButtonPressed(ManipulatorButton button)
        {
            switch (button)
            {
                case ManipulatorButton.Primary:
                    return ButtonStrength.Primary >= 1.0f;
                case ManipulatorButton.Secondary:
                    return ButtonStrength.Secondary >= 1.0f;
                case ManipulatorButton.Tertiary:
                    return ButtonStrength.Tertiary >= 1.0f;
                default:
                    return false;
            }
        }

        public bool WasButtonPressed(ManipulatorButton button)
        {
            switch (button)
            {
                case ManipulatorButton.Primary:
                    return (OldButtons & ManipulatorButtons.Primary) != 0;
                case ManipulatorButton.Secondary:
                    return (OldButtons & ManipulatorButtons.Secondary) != 0;
                case ManipulatorButton.Tertiary:
                    return (OldButtons & ManipulatorButtons.Tertiary) != 0;
                default:
                    return false;
            }
        }

        [EnumFlag]
        [Tooltip("Manipulator tags indicate the 'kind' of Manipulator this is, and allow code to act on kinds of Manipulators rather than specific Manipulators.")]
        public ManipulatorTags Tags = ManipulatorTags.Ray;
        [Tooltip("The diameter of the sphere that is used for collision detection at the TargetTransform")]
        public float Size = 0.01f;
        [Tooltip("The Field of View for this Manipulator's ray/cone cast. This is more expensive if not zero, but provides near-miss targeting")]
        public float FOV = 0f;
        [Tooltip("Allows a manipulator to only target beyond a certain distance.")]
        public float MinTargetDistance = 0f;
        [Tooltip("How long is the ray? If nothing is collided before this distance the TargetTransform will be set to this distance.")]
        public float MaxTargetDistance = 4.0f;

        [Group(InspectorGroups.Filtering)]
        [Tooltip("A filter applied to this Manipulator's position. Can be used to reduce noise.")]
        public FilterParameters PositionFilter;
        [Group(InspectorGroups.Filtering)]
        [Tooltip("A filter applied to this Manipulator's rotation. Can be used to reduce noise.")]
        public FilterParameters RotationFilter;
        [Group(InspectorGroups.Filtering)]
        [Tooltip("A filter applied to this Manipulator's velocity. Can be used to reduce noise.")]
        public FilterParameters VelocityFilter;
        [Group(InspectorGroups.Filtering)]
        [Tooltip("A filter applied to this Manipulator's angular velocity. Can be used to reduce noise.")]
        public FilterParameters AngularVelocityFilter;
        [HideInInspector] public (Filter<Vector3> Position, Filter<Quaternion> Rotation) ManipulatorFilters;
        [HideInInspector] public (Filter<Vector3> Position, Filter<Quaternion> Rotation) TargetVelocityFilters;

        [Group(InspectorGroups.Suppression)]
        [Tooltip("Should be set by the owning Device to suppress this manipulator.  Suppressed manipulators are ignored by Input Router, and don't render.")]
        public bool isOwnSuppressed = false;
        [Group(InspectorGroups.Suppression)]
        [Tooltip("Should be set by application logic to suppress this manipulator.  Suppressed manipulators are ignored by Input Router, and don't render.")]
        public bool isSuppressed = false;
        [Group(InspectorGroups.Suppression)]
        [Tooltip("Typically set by Interaction Controller, when true the manipulator will do collision detection, but won't send events or render.")]
        public bool IsTargetOnly = false;
        [HideInInspector] public bool WasTargetOnly = false;

        // If IsSuppressed == true, the manipulator won't send any input events.  It may still be updated depending on IsUpdating.
        public bool IsSuppressed {
            get { return isSuppressed || isOwnSuppressed || Device != null && (Device.Captured.Manipulator != null && Device.Captured.Manipulator != this || Device.SuppressManipulators); }
            set { isSuppressed = value; }
        }

        [InspectorProperty]
        public bool IsUpdating => enabled && gameObject.activeInHierarchy;

        [InspectorProperty]
        public bool IsActive => !IsSuppressed && IsUpdating;

        [InspectorProperty]
        public bool IsVisible => IsActive && !IsTargetOnly;

        [InspectorProperty]
        public bool IsCaptured => Device && Device.Captured != null && Device.Captured.Manipulator == this && Device.Captured.Target;

        [InspectorProperty]
        public Element CapturedBy => IsCaptured ? Device.Captured.Target : null;

        [InspectorProperty]
        public float CapturedTargetDistance // distance offset from manipulator origin
        {
            get { return IsCaptured ? Device.Captured.TargetDistance : 0f; }
            set { if (IsCaptured) Device.Captured.TargetDistance = value;  }
        }

        public Quaternion CapturedTargetRayOffset // offset from manipulator primary ray
        {
            get { return IsCaptured ? Device.Captured.TargetRayOffset : Quaternion.identity; }
            set { if (IsCaptured) Device.Captured.TargetRayOffset = value; }
        }

        public Quaternion CapturedCursorRotationOffset // offset from manipulator origin
        {
            get { return IsCaptured ? Device.Captured.CursorRotationOffset : Quaternion.identity; }
            set { if (IsCaptured) Device.Captured.CursorRotationOffset = value; }
        }

        [InspectorProperty]
        public Transform CapturedOriginAnchor // manipulator origin offset from chest at the point capture was aquired (can be used for hand mapping)
        {
            get { return IsCaptured ? Device.Captured.OriginAnchor : null; }
        }

        public void ReleaseCapture()
        {
            var capturedElement = CapturedBy;
            if (capturedElement)
            {
                InteractionManager.ReleaseCapture(this);
            }
        }

        [InspectorProperty]
        public bool GotHit { get; set; }

        [InspectorProperty]
        public Element TargetElement => TargetTracking.Element;

        [InspectorProperty]
        public bool TargetAssisted { get; set; }

        [InspectorProperty]
        public Vector3 TargetVelocity { get; set; }

        public Quaternion TargetAngularVelocity { get; set; }

        [HideInInspector] public ManipulatorElementTracking TargetTracking = new ManipulatorElementTracking();
        [HideInInspector] public ManipulatorElementTracking OriginTracking = new ManipulatorElementTracking();

        [HideInInspector] public Dictionary<Element, ElementCollisionInfo> OldOriginCollisionInfo;
        [HideInInspector] public Dictionary<Element, ElementCollisionInfo> OriginCollisionInfo;

        [HideInInspector] public Vector3 LastTargetPosition;
        [HideInInspector] public Quaternion LastTargetRotation;

        protected override void Start()
        {
            base.Start();
            if (!TargetTransform) {
                var go = new GameObject("TargetTransform");
                go.transform.SetParent(transform, false);
                TargetTransform = go.transform;
            }
            TargetTracking.Transform = TargetTransform;
            OriginTracking.Transform = transform;
            Device.RegisterManipulator(this);
        }

        protected virtual void OnDestroy()
        {
            if (Device)
                Device.UnregisterManipulator(this);
        }

        internal (Filter<Vector3>, Filter<Quaternion>) CreateManipulatorFilters()
        {
            if (PositionFilter != null && RotationFilter != null)
                return (PositionFilter.CreateFilter<Vector3>(), RotationFilter.CreateFilter<Quaternion>());
            return (Filters.Identity<Vector3>(), Filters.Identity<Quaternion>());
        }

        internal (Filter<Vector3>, Filter<Quaternion>) CreateVelocityFilters()
        {
            if (VelocityFilter != null && AngularVelocityFilter != null)
                return (VelocityFilter.CreateFilter<Vector3>(), AngularVelocityFilter.CreateFilter<Quaternion>());
            return (Filters.Identity<Vector3>(), Filters.Identity<Quaternion>());
        }

        public void ApplyTransformFilters(Transform trackingSpace)
        {
            if (Device.Driver.DeviceManager.EnableManipulatorFiltering && IsActive)
            {
                if (ManipulatorFilters.Position == null)
                    ManipulatorFilters = CreateManipulatorFilters();

                // apply filters - this must be done here to ensure the filter applies to the target point
                // filters contain state, so they should be done in tracking space, to factor out movement caused by locomotion
                transform.position = trackingSpace.TransformPoint(ManipulatorFilters.Position(trackingSpace.InverseTransformPoint(transform.position), Time.deltaTime));
                transform.rotation = trackingSpace.TransformRotation(ManipulatorFilters.Rotation(trackingSpace.InverseTransformRotation(transform.rotation), Time.deltaTime));
            }
            else
            {
                ManipulatorFilters = (null, null);
            }
        }

        public void ApplyVelocityFilters()
        {
            if (Device.Driver.DeviceManager.EnableManipulatorFiltering && IsActive)
            {
                if (TargetVelocityFilters.Position == null)
                    TargetVelocityFilters = CreateVelocityFilters();

                var instantVelocity = TargetTransform.position - LastTargetPosition;
                var instantAngularVelocity = FuncMath<Quaternion>.Difference(TargetTransform.rotation, LastTargetRotation);
                LastTargetPosition = TargetTransform.position;
                LastTargetRotation = TargetTransform.rotation;
                TargetVelocity = TargetVelocityFilters.Position(instantVelocity, Time.deltaTime);
                TargetAngularVelocity = TargetVelocityFilters.Rotation(instantAngularVelocity, Time.deltaTime);
            }
            else
            {
                TargetVelocityFilters = (null, null);
            }
        }

        public void ResetFilters()
        {
            // throw out the existing filters, we will re-create them when they become active to ensure fresh filter state
            ManipulatorFilters = (null, null);
            TargetVelocityFilters = (null, null);
        }

        public bool SupportedByTagMask(ManipulatorTags mask)
        {
            return (Tags & ~mask) == ManipulatorTags.None;
        }
        public bool HasAllTags(ManipulatorTags mask)
        {
            return (Tags & mask) == mask;
        }

        public bool HasAnyTags(ManipulatorTags mask)
        {
            return (Tags & mask) != ManipulatorTags.None;
        }

        public void SetTags(ManipulatorTags tags)
        {
            Tags |= tags;
        }

        public void RemoveTags(ManipulatorTags tags)
        {
            Tags &= ~tags;
        }

        public ElementCollisionDepth GetOriginCollisionDepth()
        {
            if (IsActive && OriginTracking.Element && OriginTracking.CollisionInfo != null)
            {
                if (OriginTracking.CollisionInfo.TryGetValue(OriginTracking.Element, out var collisionInfo))
                    return collisionInfo.Depth;
            }
            return ElementCollisionDepth.None;
        }

        public ElementCollisionDepth GetTargetCollisionDepth()
        {
            if (IsActive && TargetTracking.Element && TargetTracking.CollisionInfo != null)
            {
                if (TargetTracking.CollisionInfo.TryGetValue(TargetTracking.Element, out var collisionInfo))
                    return collisionInfo.Depth;
            }
            return ElementCollisionDepth.None;
        }

        public void TransferCapture(Element target)
        {
            if (!IsCaptured) return;
            InteractionManager.TransferCapture(this, target);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(Manipulator))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Manipulator> { }

#endif
    }
}

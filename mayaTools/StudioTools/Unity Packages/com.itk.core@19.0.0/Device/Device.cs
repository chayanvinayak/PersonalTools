using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public class CaptureData
    {
        public Manipulator Manipulator;
        public Element Target;
        public Plane TargetHitPlane;

        float depth = 0f;
        public float TargetDistance { get { return depth; } set { depth = Mathf.Max(0f, value); } }
        public Quaternion TargetRayOffset; // Captured offset relative to the manipulator primary ray.
        public Quaternion CursorRotationOffset; // Captured offset relative to the manipulator origin.

        public ManipulatorButton Button;
        public ElementCollisionDepth CollisionDepth;
        public Transform OriginAnchor;
    }

    [InspectorHelp("The ITK abstraction for a physical or virtual input device.",
                   "A Device typically represents a 'tool' that a user can use for input, however it doesn't have to correspond to a physical tool (e.g. hand tracking).\n\n" +
                   "Devices can manage zero or more Manipulators, which perform the actual input.\n" +
                   "Devices can optionally control parts of the ITK skeleton.")]
    [AddComponentMenu("ITK/Core/Device")]
    public class Device : DependBehavior
    {
        [Tooltip("The driver that owns this device.")]
        [Depend(Flags = DependFlags.Ancestor | DependFlags.Sibling)]
        public DeviceDriver Driver;

        [EnumFlag]
        [Tooltip("Device tags indicate the 'kind' of device this is, and allow code to act on kinds of devices rather than specific devices.")]
        public DeviceTags Tags;

        [Group(InspectorGroups.Suppression)]
        [Tooltip("This should only be set by the Device itself.  If true, its manipulators will all be suppressed.")]
        public bool SuppressOwnManipulators = false;


        [Group(InspectorGroups.Suppression)]
        [Tooltip("This should set by application logic, not the Device itself.  If true, its manipulators will all be suppressed.")]
        public bool suppressManipulators = false;

        public bool SuppressManipulators { get { return suppressManipulators || SuppressOwnManipulators; } set { suppressManipulators = value; } }

        public CaptureData Captured = new CaptureData();

        [HideInInspector]
        public  List<Manipulator> Manipulators = new List<Manipulator>();

        [Tooltip("When multiple devices claim to be held, the device with the highest priority wins.")]
        public int Priority = 0;

        [InspectorProperty]
        public bool RequestActive { get; protected set; }

        [InspectorProperty]
        public bool IsActiveDevice => Driver && Driver.DeviceManager && ((Driver.DeviceManager.LeftDevice == this || Driver.DeviceManager.RightDevice == this) || IsActiveOverride);

        public bool IsActiveOverride = false;

        [Group(InspectorGroups.ActiveDevices)]
        public bool HideHandWhileActive = false;
        [Group(InspectorGroups.ActiveDevices)]
        [ExtendedScriptableObject]
        public HandSnapshot LeftHandSnapshot;
        [Group(InspectorGroups.ActiveDevices)]
        public Transform LeftHandSnapshotRelativeTo;
        [Group(InspectorGroups.ActiveDevices)]
        [ExtendedScriptableObject]
        public HandSnapshot RightHandSnapshot;
        [Group(InspectorGroups.ActiveDevices)]
        public Transform RightHandSnapshotRelativeTo;

        protected override void Start()
        {
            base.Start();
            Captured.OriginAnchor = new GameObject("CapturedOriginAnchor").transform;
            Captured.OriginAnchor.SetParent(SceneOrigin.Instance.transform, false);
            Driver.RegisterDevice(this);
        }

        protected virtual void OnDestroy()
        {
            if (Driver)
                Driver.UnregisterDevice(this);
        }

        public void RegisterManipulator(Manipulator manipulator)
        {
            Manipulators.Add(manipulator);
        }

        public void UnregisterManipulator(Manipulator manipulator)
        {
            if (manipulator.Device != this || !Manipulators.Contains(manipulator))
                return;
            Manipulators.Remove(manipulator);
        }

        public bool HasAllTags(DeviceTags mask)
        {
            return (Tags & mask) == mask;
        }

        public bool HasAnyTags(DeviceTags mask)
        {
            return (Tags & mask) != DeviceTags.None;
        }

        public Manipulator FindManipulator(ManipulatorTags tags)
        {
            return Manipulators.Find((m) => m && m.gameObject.activeInHierarchy && m.HasAllTags(tags));
        }

        // A device might have some device-specific indication that a pinch is preferred such as a hand being raised with fingers in a "c" position.
        [InspectorProperty]
        public virtual float IntentToPinch => 0f;

        // A device might have some device-specific indication that a poke is preferred such as a hand being in a 'pointing' shape with thumb tucked in
        [InspectorProperty]
        public virtual float IntentToPoke => 0f;


        protected List<Device> AttachedDevices = new List<Device>();
        protected Device AttachedTo = null;
        [Tooltip("Defines the type of devices this device can be attached to. When a device becomes active, compatible attachable devices will attach to it")]
        public DeviceTags AttachmentFlags = DeviceTags.None;

        public virtual bool CanAttachTo(Device device)
        {
            return AttachmentFlags != DeviceTags.None && !device.HasAllTags(DeviceTags.Attachable) && device.HasAllTags(AttachmentFlags);
        }

        public virtual void DetachDevices()
        {
            foreach (var device in AttachedDevices)
                device.DetachFrom(this);
            AttachedDevices.Clear();
        }

        public virtual void DetachDevice(Device device)
        {
            device.DetachFrom(this);
            AttachedDevices.Remove(device);
        }

        public virtual void AttachDevice(Device device)
        {
            device.AttachTo(this);
            AttachedDevices.Add(device);
        }

        protected virtual void AttachTo(Device device)
        {
            AttachedTo = device;
            SuppressOwnManipulators = true;
        }

        protected virtual void DetachFrom(Device device)
        {
            AttachedTo = null;
            SuppressOwnManipulators = false;
        }

        [Group(InspectorGroups.Commands)]
        [Depend] public CommandManager CommandManager;

#if UNITY_EDITOR
        [CustomEditor(typeof(Device))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Device> { }

#endif
    }
}

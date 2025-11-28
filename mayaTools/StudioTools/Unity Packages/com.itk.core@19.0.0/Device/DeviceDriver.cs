using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("Manages one or more devices.",
                   "A DeviceDriver typically interacts with a lower level SDK, and produces/manages ITK Devices.")]
    [AddComponentMenu("ITK/Core/DeviceDriver")]
    public class DeviceDriver : SafeEnableBehavior
    {
        [Group(InspectorGroups.Debugging)] public bool EnableDebugVisuals = false;
        [Depend] public DeviceManager DeviceManager;

        [Group(InspectorGroups.ManipulatorTypes)]
        [Tooltip("If false, this device will suppress any Ray manipulators it manages.")]
        public bool EnableRays = true;
        [Group(InspectorGroups.ManipulatorTypes)]
        [Tooltip("If false, this device will suppress any Poke manipulators it manages.")]
        public bool EnablePokes = true;
        [Group(InspectorGroups.ManipulatorTypes)]
        [Tooltip("If false, this device will suppress any Pinch manipulators it manages.")]
        public bool EnablePinches = true;

        List<Device> _devices;
        public List<Device> Devices
        {
            get
            {
                if (_devices == null)
                    _devices = new List<Device>();
                return _devices;
            }
        }

        protected override void SafeEnable()
        {
            base.SafeEnable();
            DeviceManager.RegisterDriver(this);
        }

        protected override void SafeDisable()
        {
            if(DeviceManager) DeviceManager.UnregisterDriver(this);
        }

        public void RegisterDevice(Device device)
        {
            Devices.Add(device);
        }

        public void UnregisterDevice(Device device)
        {
            if (device.Driver != this || !Devices.Contains(device))
                return;
            Devices.Remove(device);
        }


#if UNITY_EDITOR
        [CustomEditor(typeof(DeviceDriver))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<DeviceDriver> { }

#endif
    }
}

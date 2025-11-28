using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    /// <summary>
    /// Which hand is active?  Devices on inactive hands are suppressed.
    /// </summary>
    public enum ActiveHand
    {
        None,
        Left,
        Right,
        Both,
    }

    [InspectorHelp("Manages device drivers, determines the active devices, and active hands.",
                   "Drivers plugin to DeviceManager with RegisterDriver.\n" +
                   "InputRouter uses these registered Drivers to find Manipulators.\n\n" +
                   "DeviceManager selects a single device for each hand to be considered 'Active'. Inactive devices/manipulators are supressed.\n\n" +
                   "Device Manager maintains the 'ActiveHand'. Devices on the inactive hand are supressed.")]
    [AddComponentMenu("ITK/Core/DeviceManager")]
    public class DeviceManager : MonoBehaviour, ISupportDependCaching
    {
        [Tooltip("If false, Manipulators will no longer filter their position/rotation.")]
        public bool EnableManipulatorFiltering = true;

        List<DeviceDriver> _drivers;
        public List<DeviceDriver> Drivers
        {
            get
            {
                if (_drivers == null)
                    _drivers = new List<DeviceDriver>();
                return _drivers;
            }
        }

        [Group(InspectorGroups.ActiveHand)]
        [Tooltip("If true, the ActiveHand will automatically switch when devices request it. Otherwise it's up to the application to set the ActiveHand.")]
        public bool AutoActiveHand = true;
        [Group(InspectorGroups.ActiveHand)]
        [Tooltip("Determines which hand is considered 'active'. Manipulator on inactive hands are typically suppressed.")]
        public ActiveHand ActiveHand = ActiveHand.Right;

        [Group(InspectorGroups.ActiveDevices)]
        [Tooltip("Which device is currently being used by your Left hand?")]
        public Device LeftDevice;
        [Group(InspectorGroups.ActiveDevices)]
        [Tooltip("Which device is currently being used by your Right hand?")]
        public Device RightDevice;


        /// <summary>
        /// This is typically called by a Driver or Device to request that the active hand is changed.
        /// </summary>
        public virtual void RequestActiveHand(ActiveHand activeHand)
        {
            if (AutoActiveHand) ActiveHand = activeHand;
        }

        /// <summary>
        /// Drivers need to call this typically when they're enabled/started, so that DeviceManager knows about them.
        /// </summary>
        public void RegisterDriver(DeviceDriver driver)
        {
            Drivers.Add(driver);
        }

        /// <summary>
        /// Drivers need to call this when they are disabled / destroyed.
        /// </summary>
        public void UnregisterDriver(DeviceDriver driver)
        {
            if (driver.DeviceManager != this || !Drivers.Contains(driver))
                throw new System.Exception("Unknown driver");
            Drivers.Remove(driver);
        }

        protected void Update()
        {
            var prevRight = RightDevice;
            RightDevice = GetActiveDevice(DeviceTags.Right | DeviceTags.Hand);
            var prevLeft = LeftDevice;
            LeftDevice = GetActiveDevice(DeviceTags.Left | DeviceTags.Hand);

            UpdateAttachments(prevRight, RightDevice);
            UpdateAttachments(prevLeft, LeftDevice);
        }

        /// <summary>
        /// Decides which device is active by sorting devices match the tags (and request to be active) by priority.
        /// </summary>
        /// <param name="tags"></param>
        /// <returns>Active Device</returns>
        Device GetActiveDevice(DeviceTags tags)
        {
            /* Too much allocation
            var heldDevices = (from driver in Drivers
                               from device in driver.Devices
                               where device.IsHeld && (device.Tags & tags) == tags
                               orderby device.Priority descending
                               select device);

            //Debug.Log($"Held Devices ({tags}): {string.Join(",", heldDevices)}");
            return heldDevices.FirstOrDefault();
            */
            Device activeDevice = null;
            for (var dr = 0; dr < Drivers.Count; ++dr)
            {
                var driver = Drivers[dr];
                for (var de = 0; de < driver.Devices.Count; ++de)
                {
                    var device = driver.Devices[de];
                    if (device.RequestActive && (device.Tags & tags) == tags)
                    {
                        if (activeDevice == null || activeDevice.Priority < device.Priority)
                            activeDevice = device;
                    }
                }
            }

            return activeDevice;
        }

        //TODO right now attachments is coupled with the concept of active devices. 
        void UpdateAttachments(Device previouslyActive, Device currentlyActive)
        {
            if (previouslyActive == currentlyActive)
                return;

            if (previouslyActive != null)
                previouslyActive.DetachDevices();

            if (currentlyActive != null)
            {
                for (var dr = 0; dr < Drivers.Count; ++dr)
                {
                    var driver = Drivers[dr];
                    for (var de = 0; de < driver.Devices.Count; ++de)
                    {
                        var device = driver.Devices[de];
                        if (device.CanAttachTo(currentlyActive))
                            currentlyActive.AttachDevice(device);
                    }
                }
            }
        }


#if UNITY_EDITOR
        [CustomEditor(typeof(DeviceManager))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<DeviceManager> { }

#endif
    }
}

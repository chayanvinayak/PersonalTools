using System;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("A class of devices that provides ray, pinch, and/or poke manipulators.",
                   "Not all devices need to provide manipulators, but those that due can benifit from functionality of StandardDevice.\n\n" +
                   "StandardDevice provides default behavior for debug visualizations, active hand management, and confidence management")]
    public class StandardDevice<T> : Device where T : DeviceDriver
    {
        [Depend] public Player Player;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Optional, FilterMethodName = nameof(FilterFarField))]
        [Tooltip("Standard Devices can optionally manage a Far Field manipulator")]
        public Manipulator FarFieldManipulator;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Optional, FilterMethodName = nameof(FilterMidField))]
        [Tooltip("Standard Devices can optionally manage a Mid Field manipulator")]
        public Manipulator MidFieldManipulator;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Optional, FilterMethodName = nameof(FilterNearField))]
        [Tooltip("Standard Devices can optionally manage a Near Field manipulator")]
        public Manipulator NearFieldManipulator;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Optional, FilterMethodName = nameof(FilterPoke))]
        [Tooltip("Standard Devices can optionally manage a Poke manipulator")]
        public Manipulator PokeManipulator;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public DebugVisualizer DebugVisualizer;
        [Flags]
        public enum DebugVisualizerFlags
        {
            None = 0,
            Suppression = 1 << 0,
            Details = 1 << 1,
        }
        [EnumFlag] [Group(InspectorGroups.Debugging)]
        [Tooltip("Control which debug visualizations are enabled.")]
        public DebugVisualizerFlags DebugVisualization;


        public new T Driver { get { return base.Driver as T; } }
        public float RawConfidence { get; protected set; }
        public float FilteredConfidence { get; protected set; }

        [Group(InspectorGroups.Filtering)]
        [Tooltip("Filtering applied to the devices confidence can smooth out noise.")]
        public FilterParameters ConfidenceFilterParameters;
        protected Filter<float> ConfidenceFilter;

        protected Vector3 InitialFarFieldLocalPosition;
        protected Quaternion InitialFarFieldLocalRotation;
        protected Vector3 InitialMidFieldLocalPosition;
        protected Quaternion InitialMidFieldLocalRotation;
        protected Vector3 InitialPokeLocalPosition;
        protected Quaternion InitialPokeLocalRotation;
        protected Vector3 InitialNearFieldLocalPosition;
        protected Quaternion InitialNearFieldLocalRotation;

        protected override void Start()
        {
            base.Start();

            if (ConfidenceFilterParameters != null) ConfidenceFilter = ConfidenceFilterParameters.CreateFilter<float>();
            if (FarFieldManipulator)
            {
                InitialFarFieldLocalPosition = FarFieldManipulator.transform.localPosition;
                InitialFarFieldLocalRotation = FarFieldManipulator.transform.localRotation;
            }
            if (MidFieldManipulator)
            {
                InitialMidFieldLocalPosition = MidFieldManipulator.transform.localPosition;
                InitialMidFieldLocalRotation = MidFieldManipulator.transform.localRotation;
            }
            if (NearFieldManipulator)
            {
                InitialNearFieldLocalPosition = NearFieldManipulator.transform.localPosition;
                InitialNearFieldLocalRotation = NearFieldManipulator.transform.localRotation;
            }
            if (PokeManipulator)
            {
                InitialPokeLocalPosition = PokeManipulator.transform.localPosition;
                InitialPokeLocalRotation = PokeManipulator.transform.localRotation;
            }
        }

        protected bool FilterFarField(Manipulator manipulator) => manipulator.gameObject.activeInHierarchy && (manipulator.InteractionDistance & InteractionDistance.FarField) != 0;
        protected bool FilterMidField(Manipulator manipulator) => manipulator.gameObject.activeInHierarchy && (manipulator.InteractionDistance & InteractionDistance.MidField) != 0;
        protected bool FilterNearField(Manipulator manipulator) => manipulator.gameObject.activeInHierarchy && (manipulator.InteractionDistance & InteractionDistance.NearField) != 0;
        protected bool FilterPoke(Manipulator manipulator) => manipulator.gameObject.activeInHierarchy && manipulator.HasAnyTags(ManipulatorTags.Poke);

        protected virtual void Update()
        {
            SuppressOwnManipulators = false;
            var deviceManager = Driver.DeviceManager;
            var leftHandDevice = HasAllTags(DeviceTags.Left | DeviceTags.Hand);
            var leftHandOccupied = deviceManager.LeftDevice != null && deviceManager.LeftDevice != this;
            var rightHandDevice = HasAllTags(DeviceTags.Right | DeviceTags.Hand);
            var rightHandOccupied = deviceManager.RightDevice != null && deviceManager.RightDevice != this;
            var twoHandDevice = leftHandDevice && rightHandDevice;

            // Is something else held?
            if (twoHandDevice && leftHandOccupied && rightHandOccupied ||
                !twoHandDevice && leftHandDevice && leftHandOccupied ||
                !twoHandDevice && rightHandDevice && rightHandOccupied)
            {
                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
                {
                    DebugVisualizer.DrawText($"{this}: SuppressOwnManipulators because another device is held.");
                }
                SuppressOwnManipulators = true;
            }

            // Is this in a inactive hand?
            if (deviceManager.ActiveHand != ActiveHand.Both &&
                (leftHandDevice && !rightHandDevice && deviceManager.ActiveHand != ActiveHand.Left ||
                 rightHandDevice && !leftHandDevice && deviceManager.ActiveHand != ActiveHand.Right))
            {
                if (DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
                {
                    DebugVisualizer.DrawText($"{this}: SuppressOwnManipulators because hand is inactive.");
                }
                SuppressOwnManipulators = true;
            }

            if (AttachedTo != null)
            {
                SuppressOwnManipulators = true;
            }

            //Debug.Log($"{GetType()}: left {leftHandDevice} {leftHandOccupied} right {rightHandDevice} {rightHandOccupied} {SuppressOwnManipulators}");

            RawConfidence = GetConfidence();
            if (ConfidenceFilter != null) FilteredConfidence = ConfidenceFilter(RawConfidence, Time.deltaTime); else FilteredConfidence = RawConfidence;

            if (FarFieldManipulator) UpdateFarField();
            if (MidFieldManipulator) UpdateMidField();
            if (NearFieldManipulator) UpdateNearField();
            if (PokeManipulator) UpdatePoke();

            if (CanChangeActiveHand && (leftHandDevice || rightHandDevice))
            {
                var requestActiveHand = IsManipulatorRequestingActiveHand(FarFieldManipulator) ||
                                        IsManipulatorRequestingActiveHand(MidFieldManipulator) ||
                                        IsManipulatorRequestingActiveHand(NearFieldManipulator) ||
                                        IsManipulatorRequestingActiveHand(PokeManipulator);
                if (requestActiveHand)
                    deviceManager.RequestActiveHand(leftHandDevice ? ActiveHand.Left : ActiveHand.Right);
            }

            if (Driver.EnableDebugVisuals) DrawDebugVisuals();
        }

        protected virtual bool IsManipulatorRequestingActiveHand(Manipulator manipulator)
        {
            return manipulator &&
                   manipulator.IsActive &&
                   manipulator.IsButtonPressed(ManipulatorButton.Primary) &&
                   Player.Skeleton.Head.IsVisible(manipulator.transform.position);
        }

        [InspectorProperty]
        protected virtual bool CanChangeActiveHand => FilteredConfidence > 0.8f;

        [InspectorProperty]
        protected virtual bool CanConfidentlyManipulate => FilteredConfidence > 0.1f;

        protected virtual float GetConfidence()
        {
            // derived types can override
            return 1.0f;
        }

        protected virtual void UpdateFarField()
        {
            var manip = FarFieldManipulator;

            // must be set every frame to drive filtering
            manip.transform.localPosition = InitialFarFieldLocalPosition;
            manip.transform.localRotation = InitialFarFieldLocalRotation;

            manip.isOwnSuppressed = !Driver.EnableRays || !CanConfidentlyManipulate;
            if (manip.isOwnSuppressed && DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
            {
                DebugVisualizer.DrawText($"{this}: Far Field isOwnSuppressed (!Driver.EnableRays={!Driver.EnableRays} || !CanConfidentlyManipulate={!CanConfidentlyManipulate})");
            }
        }

        protected virtual void UpdateMidField()
        {
            var manip = MidFieldManipulator;

            // must be set every frame to drive filtering
            manip.transform.localPosition = InitialMidFieldLocalPosition;
            manip.transform.localRotation = InitialMidFieldLocalRotation;

            manip.isOwnSuppressed = !Driver.EnablePinches || !CanConfidentlyManipulate;
            if (manip.isOwnSuppressed && DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
            {
                DebugVisualizer.DrawText($"{this}: Mid Field isOwnSuppressed (!Driver.EnablePinches={!Driver.EnablePinches} || !CanConfidentlyManipulate={!CanConfidentlyManipulate})");
            }
        }

        protected virtual void UpdateNearField()
        {
            var manip = NearFieldManipulator;

            // must be set every frame to drive filtering
            manip.transform.localPosition = InitialNearFieldLocalPosition;
            manip.transform.localRotation = InitialNearFieldLocalRotation;

            manip.isOwnSuppressed = !Driver.EnablePinches || !CanConfidentlyManipulate;
            if (manip.isOwnSuppressed && DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
            {
                DebugVisualizer.DrawText($"{this}: Near Field isOwnSuppressed (!Driver.EnablePinches={!Driver.EnablePinches} || !CanConfidentlyManipulate={!CanConfidentlyManipulate})");
            }
        }

        protected virtual void UpdatePoke()
        {
            var poke = PokeManipulator;

            // must be set every frame to drive filtering
            poke.transform.localPosition = InitialPokeLocalPosition;
            poke.transform.localRotation = InitialPokeLocalRotation;

            poke.isOwnSuppressed = !Driver.EnablePokes || !CanConfidentlyManipulate;
            if (poke.isOwnSuppressed && DebugVisualizer && (DebugVisualization & DebugVisualizerFlags.Suppression) != 0)
            {
                DebugVisualizer.DrawText($"{this}: Poke isOwnSuppressed (!Driver.EnablePokes={!Driver.EnablePokes} || !CanConfidentlyManipulate={!CanConfidentlyManipulate})");
            }
        }

        protected virtual void DrawDebugVisuals()
        {
            // derived types can override
        }
    }

    public abstract class ChiralDevice<T> : StandardDevice<T>, IProvide<Chirality> where T : DeviceDriver
    {
        public Chirality Chirality;  // intentionally not a depend
        [Depend(FilterMethodName = nameof(FilterHandSkeleton))] public HandSkeleton HandSkeleton;
        protected bool FilterHandSkeleton(HandSkeleton hand) => hand.Chirality == Chirality;

        Chirality IProvide<Chirality>.Provide() => Chirality;

        [Group(InspectorGroups.Debugging)]
        public bool IsLeft => Chirality == Chirality.Left;
        [Group(InspectorGroups.Debugging)]
        public bool IsRight => Chirality == Chirality.Right;

        protected override float GetConfidence()
        {
            return IsAnotherDeviceActive ? 0f : GetConfidenceCore();
        }

        protected abstract float GetConfidenceCore();

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool IsAnotherDeviceActive => Driver && Driver.DeviceManager && (Chirality == Chirality.Left ?
            Driver.DeviceManager.LeftDevice != null && Driver.DeviceManager.LeftDevice != this :
            Driver.DeviceManager.RightDevice != null && Driver.DeviceManager.RightDevice != this);
    }
}

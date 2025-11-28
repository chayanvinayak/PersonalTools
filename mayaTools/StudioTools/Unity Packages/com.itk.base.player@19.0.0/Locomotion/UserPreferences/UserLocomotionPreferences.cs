using System;
using UnityEngine;

namespace ITK
{
    // These are set each frame to control locomotion
    public class LocomotionControls
    {
        public Vector3 MoveDirection;
        public float RotateAmount;
        public bool Jump;
        public bool Crouch;
        public bool Run;
        public bool Glide;
        public float TiltSteering;
    }

    public enum LocomotionMovementPreference
    {
        Smooth,
        Teleport,
    }

    public enum LocomotionRotationPreference
    {
        Smooth,
        Snap,
        // SmoothSnap, TBD
    }

    [Serializable]
    public class LocomotionComfortPreferences
    {
        public VignettePreference MovingVignette = VignettePreference.VignetteLow;
        public VignettePreference RotationVignette = VignettePreference.VignetteMedium;
        public VignettePreference AirVignette = VignettePreference.VignetteMedium;
        public float VignetteHardness = 0.75f;
        public float VignetteResponsiveness = 0.75f;
    }

    public enum VignettePreference
    {
        None,
        VignetteLow,
        VignetteMedium,
        VignetteHigh,
    }

    [CreateAssetMenu(fileName = "UserLocomotionPreferences", menuName = "ITK/Locomotion/User Locomotion Preferences")]
    public class UserLocomotionPreferences : ScriptableObject
    {
        public LocomotionComfortPreferences ComfortPreferences;
        public LocomotionMovementPreference Movement = LocomotionMovementPreference.Teleport;

        [Tooltip("Are rotations smooth or snapped to descrete angles?")]
        public LocomotionRotationPreference Rotation = LocomotionRotationPreference.Snap;
        public bool EnableGliding = true;
        public bool EnalbeTiltSteering = true;

        public float MoveSpeedFactor = 1.0f;
        [Tooltip("How fast should the player rotate (deg/sec)?")]
        public float RotationSpeed = 90f;

        [Tooltip("If snapping, what is the RotateAmount that will cause a Fast Snapping to reset?")]
        public float FastSnappingMin = 0.05f;

        [Tooltip("If snapping, what is the initial RotateAmount that will cause a Fast Snap?")]
        public float FastSnappingMax = 0.8f;

        [Tooltip("When snap-rotating, how far should the player rotate (deg)?")]
        public float SnapRotationStep = 30f;
    }
}

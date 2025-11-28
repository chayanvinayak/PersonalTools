using System;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.Serialization;

namespace ITK
{
    [Flags]
    public enum LocomotionModeFlags
    {
        FirstPerson = 1 << 0,
        Fly = 1 << 1,
        Any = -1,
    }

    [Flags]
    public enum LocomotionMechanicFlags
    {
        Walk      = 1 << 0,
        Run       = 1 << 1,
        Rotate    = 1 << 2,
        Jump      = 1 << 3,
        Crouch    = 1 << 4,
        Glide     = 1 << 5,
        TiltSteer = 1 << 6,
        Fly = 1 << 7,
    }

    // These settings relate to how the presence mechanically locomotes vs. user preferences for methods of locomotion
    [CreateAssetMenu(fileName = "PresenceLocomotionSettings", menuName = "ITK/Locomotion/Presence Locomotion Settings")]
    public class PresenceLocomotionSettings : ScriptableObject
    {
        [Tooltip("What locomotion modes does this presence support")]
        public LocomotionModeFlags SupportedLocomotionModes = LocomotionModeFlags.Any;
        public LocomotionMechanicFlags EnabledMechanics = (LocomotionMechanicFlags)(-1); // all mechanics

        [Tooltip("How fast (m/s) should the player walk in first person mode?")]
        public float SpeedMove = 0.4f;
        [Tooltip("How fast (m/s) should the player fly in fly mode?")]
        public float SpeedFly = 0.3f;
        [Tooltip("When running, how the base Speed be adjusted?")]
        public float SpeedRunFactor = 1.75f;
        [Tooltip("When crouching, how the base Speed be adjusted?")]
        public float SpeedCrouchFactor = 0.3f;
        [Tooltip("When in the air, how the base Speed be adjusted for first person mode?")]
        public float AirControlFactor = 0.3f;

        [Tooltip("When on the ground, how much should inertia get dampened - similar to friction")]
        public float InertiaDampeningGround = 0.8f;
        [Tooltip("When in the air, how much should inertia get dampened - similar to friction")]
        public float InertiaDampeningAir = 0.95f;

        [Tooltip("The acceleration of gravity is controled by Physics.gravity, however the player moves at a factor of this acceleration.")]
        public float GravityFactor = 0.1f;

        [Tooltip("This curve defines the jump velocity over time. This allows for more game-like non-phsyics based jumping mechanics.")]
        public AnimationCurve JumpCurve;

        [Tooltip("What is the minimal jump duration. If the user just taps jump, they will continue to jump for MinJumpTime.")]
        [Group(InspectorGroups.Jump)]
        public float MinJumpTime = 0.2f;

        [Tooltip("This curve defines how much glide should be applied over time.")]
        public AnimationCurve GlideCurve;
        [Tooltip("Gliding converts gravity force into forward force - this defines the ratio of that conversion.")]
        public float GlideForwardFactor = 0.25f;
        [Tooltip("At the maximum GlideAmount, how much of gravity should turned into glide?")]
        public float GlideStrength = 0.95f; // at GlideAmount 1.0 we'll convert 95% of gravity into forward motion

        [Tooltip("How fast should tilting your head affect rotation? X axis it tilt amount (-1 means 90deg left +1 means right) and Y axis is rotation speed.")]
        public AnimationCurve TiltSteeringCurve;
        [Tooltip("Similar to TiltSteeringCurve, but this curve is used while gliding.")]
        public AnimationCurve TiltSteeringGlidingCurve;
        [Tooltip("Similar to TiltSteeringCurve, but this curve is used while in fly mode.")]
        public AnimationCurve TiltSteeringFlyingCurve;
    }
}

using System;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    public enum LocomotionMode
    {
        None,
        FirstPerson,
        Fly,
    }

    [AddComponentMenu("ITK/Base/Player/PresenceLocomotion")]
    [InspectorHelp("Provides virtual locomotion for a presence.",
                   "A presence can move virutally or physically within a virtual world.")]
    public class PresenceLocomotion : DependBehavior, ISupportDependCaching
    {
        [Tooltip("Used to support collision detection and sliding across walls.")]
        [Depend(Flags = DependFlags.Children)]
        [Group(InspectorGroups.Parts)]
        public CharacterController CharacterController;

        [Tooltip("The tracking space is what maps the physical space into the virtual world.")]
        [Group(InspectorGroups.Parts)]
        public Transform TrackingSpace;

        [Tooltip("The HMD should be under the TrackingSpace")]
        [Group(InspectorGroups.Parts)]
        public Transform HMD;

        [Tooltip("These settings control user perferences - locomotion controllers should respect them where possible.")]
        public UserLocomotionPreferences UserLocomotionPreferences;

        [Tooltip("These settings control how the presence behaves based on the supplied LocomotionControls")]
        public PresenceLocomotionSettings PresenceLocomotionSettings;

        [Tooltip("Specifies at a high level the sytle of Locomtion. Locomotion controllers may adapt how they map inputs to locomotion based on this mode.")]
        public LocomotionMode Mode = LocomotionMode.FirstPerson;

        [Group(InspectorGroups.Events)]
        public float MovedSmoothThreshold = 0.01f; // 10 cm / second
        [Group(InspectorGroups.Events)]
        public UnityEvent MovedSmooth;
        [Group(InspectorGroups.Events)]
        public UnityEvent MovedTeleport;
        [Group(InspectorGroups.Events)]
        public UnityEvent RotatedSnap;
        [Group(InspectorGroups.Events)]
        public UnityEvent RotatedSmooth;

        [Tooltip("If the player doesn't touch the ground for a long time, warn that a floor collider may be missing.")]
        [Group(InspectorGroups.Debugging)]
        public float FallForeverWarningDelay = 5f;
        float currentFallForeverWarningCountdown;

        [NonSerialized]
        // controllers set the controls every frame with a last-set-wins policy
        public LocomotionControls Controls;
        LocomotionControls NullControls = new LocomotionControls();

        public float RotationY => transform.rotation.eulerAngles.y;

        public bool IsJumping { get; private set; }
        public bool IsGliding { get; private set; }

        public bool IsCharacterConnected => Vector3.Distance(transform.position, CharacterController.transform.position) <= CharacterDisconnectedThreshold;
        public float CharacterDisconnectedThreshold = 0.02f;

        float previousRotateAmount;
        bool canFastSnap = true;
        Vector3 previousMovement;
        float rotationYOffset;
        float jumpTime = float.MaxValue;
        float glideTime = float.MaxValue;

        Pose initialPose;

        protected override void Start()
        {
            base.Start();
            currentFallForeverWarningCountdown = FallForeverWarningDelay;
            initialPose = transform.ToWorldPose();
        }

        public void Update()
        {
            if (Controls == null) Controls = NullControls; // so we dont have to null check

            UpdateRotation();
            UpdateMovement();
            UpdatePresence();

            // reset per-frame controls now that they're consumed
            Controls = null;
        }

        private void UpdateRotation()
        {
            var snap = false;
            var smooth = false;

            var hmdForward = HMD.forward.WithY(0f);
            CharacterController.transform.forward = hmdForward;

            // accumulate rotation into the 'offset' - this allows LocomationControllers to ignore the fact that there is snapping.
            rotationYOffset += Controls.RotateAmount * UserLocomotionPreferences.RotationSpeed * Time.deltaTime;

            if (UserLocomotionPreferences.Rotation == LocomotionRotationPreference.Snap)
            {
                // fast snapping makes it so you don't have to build up an initial 'offset'
                // if you crank it right
                if (canFastSnap && Mathf.Abs(Controls.RotateAmount) > UserLocomotionPreferences.FastSnappingMax)
                {
                    rotationYOffset = Mathf.Sign(Controls.RotateAmount) * UserLocomotionPreferences.SnapRotationStep;
                    canFastSnap = false;
                }
                else if (Mathf.Abs(Controls.RotateAmount) < UserLocomotionPreferences.FastSnappingMin ||
                    Mathf.Sign(previousRotateAmount) != Mathf.Sign(Controls.RotateAmount))
                {
                    // we don't want to have to undo previous rotation in the opposite direction
                    if (Mathf.Sign(Controls.RotateAmount) != Mathf.Sign(rotationYOffset))
                        rotationYOffset = 0f;

                    // if you switch directions reset fast snapping
                    canFastSnap = true;
                }
            }

            previousRotateAmount = Controls.RotateAmount;

            var effectiveRotation = rotationYOffset;
            if (UserLocomotionPreferences.Rotation == LocomotionRotationPreference.Snap)
            {
                effectiveRotation = Mathf.Round(effectiveRotation / UserLocomotionPreferences.SnapRotationStep) * UserLocomotionPreferences.SnapRotationStep;
                if (!Mathf.Approximately(effectiveRotation, 0f))
                {
                    smooth = true; // not really smooth, but we this triggers the rotation to happen
                }
            }
            else if (!Mathf.Approximately(effectiveRotation, 0f))
            {
                smooth = true;
            }

            // Snapping doesn't apply to tilt stearing.
            var effectiveGlideAmount = IsGliding && Controls.Glide ? PresenceLocomotionSettings.GlideCurve.Evaluate(glideTime) : 0f;
            var tiltSteeringCurve = Mode == LocomotionMode.Fly ? PresenceLocomotionSettings.TiltSteeringFlyingCurve :
                                                           IsGliding ? PresenceLocomotionSettings.TiltSteeringGlidingCurve :
                                                                       PresenceLocomotionSettings.TiltSteeringCurve;

            var tiltSteeringRotation = 0f;
            if ((PresenceLocomotionSettings.EnabledMechanics & LocomotionMechanicFlags.TiltSteer) > 0)
            {
                var tiltSteeringSpeed = tiltSteeringCurve.Evaluate(Controls.TiltSteering);
                tiltSteeringSpeed = Mathf.Lerp(tiltSteeringSpeed, tiltSteeringSpeed, effectiveGlideAmount);
                var forwardFactor = Vector3.Dot(HMD.forward.WithY(0), previousMovement.WithY(0));
                tiltSteeringRotation = tiltSteeringSpeed * forwardFactor * Time.deltaTime;
            }

            if (!Mathf.Approximately(tiltSteeringRotation, 0f))
            {
                smooth = true;
            }
            if (snap || smooth)
            {
                rotationYOffset -= effectiveRotation;
                // rotate the tracking space about the HMD
                TrackingSpace.RotateAround(HMD.position, Vector3.up, effectiveRotation + tiltSteeringRotation);
            }

            // Invoke events
            if (snap)
                RotatedSnap?.Invoke();
            if (smooth)
                RotatedSmooth?.Invoke();
        }

        private void UpdateMovement()
        {
            var controlMovement = Mode != LocomotionMode.None ? GetControlMovement() : Vector3.zero;
            var jumpMovement = Mode == LocomotionMode.FirstPerson ? GetJumpMovement() : Vector3.zero;
            var physicalMovement = GetPhysicalMovement();
            var gravityMovement = Mode == LocomotionMode.FirstPerson ? GetGravityMovement() : Vector3.zero;
            var glideMovement = Mode == LocomotionMode.FirstPerson ? GetGlideMovement(ref gravityMovement) : Vector3.zero;
            var inertiaMovement = Mode != LocomotionMode.None ? GetInertiaMovement() : Vector3.zero;

            var virtualMovement = controlMovement + jumpMovement + gravityMovement + inertiaMovement + glideMovement;

            var deltaMovement = physicalMovement + virtualMovement * Time.deltaTime;
            var previousPosition = CharacterController.transform.position;
            if (CharacterController.enabled)
            {
                CharacterController.Move(deltaMovement);
            }
            else
            {
                CharacterController.transform.position += deltaMovement;
            }
            var deltaPosition = CharacterController.transform.position - previousPosition;
            // by subtracting the physical movement we don't end up amplifying the effect.
            // inertia on physical movement is already factored into reality :)
            previousMovement = (deltaPosition - physicalMovement) / Time.deltaTime;

            // try to align the tracking space so that the HMD lines up with the character controller.
            var virtualOffsetXZ = (CharacterController.transform.position - HMD.position).WithY(0f);
            TrackingSpace.position = (TrackingSpace.position + virtualOffsetXZ).WithY(CharacterController.transform.position.y);

            if (virtualMovement.magnitude > MovedSmoothThreshold)
            {
                //Debug.Log($"controlMovement={controlMovement.ToDebugString()}, jumpMovement={jumpMovement.ToDebugString()}, gravityMovement={gravityMovement.ToDebugString()}, inertiaMovement={inertiaMovement.ToDebugString()}, glideMovement={glideMovement.ToDebugString()}");
                MovedSmooth?.Invoke();
            }
        }

        // we shuffling things around here so that we can have a single presence transform at the root that can be
        // used as the players feet position, while the charactercontroller & trackingspace remain children
        void UpdatePresence()
        {
            var characterPose = CharacterController.transform.ToWorldPose();
            var trackingSpace = TrackingSpace.transform.ToWorldPose();
            transform.SetWorldPose(new Pose(HMD.position.WithY(TrackingSpace.position.y), Quaternion.LookRotation(HMD.transform.forward.WithY(0))));
            CharacterController.transform.SetWorldPose(characterPose);
            TrackingSpace.transform.SetWorldPose(trackingSpace);
        }

        [InspectorAction]
        public void Respawn()
        {
            Teleport(initialPose);
        }

        public void Teleport(Pose worldFeetAndTrackingPose)
        {
            Teleport(worldFeetAndTrackingPose.position, worldFeetAndTrackingPose.forward);
        }

        public void Teleport(Transform feetDestination)
        {
            Teleport(feetDestination.position, feetDestination.forward);
        }
        public void Teleport(Vector3 worldFeetPosition)
        {
            Teleport(worldFeetPosition, TrackingSpace.forward);
        }

        public void CycleLocomotionMode()
        {
            switch (Mode)
            {
                case LocomotionMode.None:
                    break;
                case LocomotionMode.FirstPerson:
                    if ((PresenceLocomotionSettings.SupportedLocomotionModes & LocomotionModeFlags.Fly) > 0)
                        Mode = LocomotionMode.Fly;
                    break;
                case LocomotionMode.Fly:
                    if ((PresenceLocomotionSettings.SupportedLocomotionModes & LocomotionModeFlags.FirstPerson) > 0)
                        Mode = LocomotionMode.FirstPerson;
                    break;
            }
        }

        public void Teleport(Vector3 worldFeetPosition, Vector3 trackingForwardWorld)
        {
            Halt();

            // rotate
            var currentRotation = Quaternion.LookRotation(TrackingSpace.forward, Vector3.up);
            var desiredRotation = Quaternion.LookRotation(trackingForwardWorld.WithY(0), Vector3.up);
            var teleportDiff = FuncMath.DiffQ(desiredRotation, currentRotation);
            // rotate the tracking space about the HMD
            TrackingSpace.RotateAround(HMD.position, Vector3.up, teleportDiff.eulerAngles.y);

            var trackingOffset = CharacterController.transform.position - TrackingSpace.position;
            TrackingSpace.position = worldFeetPosition - trackingOffset;
            var wasEnabled = CharacterController.enabled;
            CharacterController.enabled = false;
            CharacterController.transform.position = worldFeetPosition;
            CharacterController.enabled = wasEnabled;

            UpdatePresence();

            MovedTeleport?.Invoke();
        }


        public void Halt()
        {
            previousMovement = Vector3.zero;
        }

        Vector3 GetInertiaMovement()
        {
            return previousMovement * (!CharacterController.enabled || CharacterController.isGrounded ?
                PresenceLocomotionSettings.InertiaDampeningGround :
                PresenceLocomotionSettings.InertiaDampeningAir);
        }

        Vector3 GetGlideMovement(ref Vector3 gravityMovement)
        {
            var glideMovement = Vector3.zero;
            // what fraction of gravity is converted into forward movement?
            if ((PresenceLocomotionSettings.EnabledMechanics & LocomotionMechanicFlags.Glide) > 0 &&
                !CharacterController.isGrounded && Controls.Glide && previousMovement.y < 0f)
            {
                if (!IsGliding)
                    glideTime = 0;

                IsGliding = true;
                var effectiveGlideAmount = PresenceLocomotionSettings.GlideStrength * PresenceLocomotionSettings.GlideCurve.Evaluate(glideTime);
                glideTime += Time.deltaTime;
                var glideEnergy = -gravityMovement.y * effectiveGlideAmount;
                gravityMovement.y *= (1.0f - effectiveGlideAmount);
                glideMovement = CharacterController.transform.forward * Mathf.Max(0f, glideEnergy) * PresenceLocomotionSettings.GlideForwardFactor;
            }
            else
            {
                IsGliding = false;
                glideTime = float.MaxValue;
            }

            return glideMovement;
        }

        Vector3 GetGravityMovement()
        {
            if (!CharacterController.enabled) return Vector3.zero;
            var gravityMovement = Vector3.up * Physics.gravity.y * PresenceLocomotionSettings.GravityFactor;
            if (CharacterController.isGrounded)
            {
                gravityMovement *= 0.05f; // very little gravity just to keep things on the ground
                currentFallForeverWarningCountdown = FallForeverWarningDelay;
            }
            else
            {
                if (!Mathf.Approximately(Physics.gravity.y, 0))
                {
                    currentFallForeverWarningCountdown -= Time.deltaTime;
                    if (currentFallForeverWarningCountdown <= 0f)
                    {
                        currentFallForeverWarningCountdown = 2f; // warn every couple seconds
                        Debug.LogWarning($"Player may be falling forever. Did you forget a floor collider?");
                    }
                }
            }

            return gravityMovement;
        }

        Vector3 GetPhysicalMovement()
        {
            // if the HMD isn't lined up with the character controler, this indicates physical locomotion
            // we will apply this in addition to virtual locomotion to the character controller.
            return (HMD.position - CharacterController.transform.position).WithY(0f);
        }

        Vector3 GetJumpMovement()
        {
            if (!CharacterController.enabled || Mathf.Approximately(Physics.gravity.y * PresenceLocomotionSettings.GravityFactor, 0.0f)) return Vector3.zero;

            // This is more of a video game jump that applies upwards until your release vs. a physics impulse
            var jumpMovement = Vector3.zero;
            if ((PresenceLocomotionSettings.EnabledMechanics & LocomotionMechanicFlags.Jump) > 0 &&
                (Controls.Jump || jumpTime < PresenceLocomotionSettings.MinJumpTime) && !IsGliding)
            {
                if (CharacterController.isGrounded)
                {
                    IsJumping = true;
                    jumpTime = 0;
                }
                jumpMovement.y += PresenceLocomotionSettings.JumpCurve.Evaluate(jumpTime);
                jumpTime += Time.deltaTime;
            }
            else
            {
                jumpTime = float.MaxValue;
                IsJumping = false;
            }

            return jumpMovement;
        }

        Vector3 GetControlMovement()
        {
            var walkEnabled = (PresenceLocomotionSettings.EnabledMechanics & LocomotionMechanicFlags.Walk) > 0;
            var runEnabled = (PresenceLocomotionSettings.EnabledMechanics & LocomotionMechanicFlags.Run) > 0;
            var controlMovement = Controls.MoveDirection;
            controlMovement *= Mode == LocomotionMode.FirstPerson ? PresenceLocomotionSettings.SpeedMove : PresenceLocomotionSettings.SpeedFly;
            controlMovement *= Controls.Crouch ? PresenceLocomotionSettings.SpeedCrouchFactor :
                                  Controls.Run ? PresenceLocomotionSettings.SpeedRunFactor :
                                                 1f;

            if (Mode == LocomotionMode.FirstPerson && !CharacterController.isGrounded)
                controlMovement *= PresenceLocomotionSettings.AirControlFactor;

            return controlMovement;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(PresenceLocomotion))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<PresenceLocomotion> { }
#endif
    }
}

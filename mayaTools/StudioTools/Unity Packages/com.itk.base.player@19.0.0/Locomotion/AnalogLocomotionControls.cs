using System;
using UnityEngine;

namespace ITK
{
    public enum CrouchMode
    {
        Manual,
        SecondaryAnalogY,
        SecondaryAnalogZ,
        PrimaryAnalogY,
    }
    public enum JumpMode
    {
        Manual,
        SecondaryAnalogY,
        SecondaryAnalogZ,
        PrimaryAnalogY,
    }
    public enum GlideMode
    {
        Manual,
        WhileJumping,
    }

    public enum TiltMode
    {
        None,
        HMDTilt,
    }

    public enum RunMode
    {
        Manual,
        Threshold,
    }

    [CreateAssetMenu(fileName = "AnalogLocomotionControls", menuName = "ITK/Locomotion/Analog Locomotion Controls")]
    public class AnalogLocomotionControls : ScriptableObject
    {
        public RunMode RunMode = RunMode.Threshold;
        public JumpMode JumpMode = JumpMode.SecondaryAnalogY;
        public CrouchMode CrouchMode = CrouchMode.SecondaryAnalogY;
        public GlideMode GlideMode = GlideMode.WhileJumping;
        public TiltMode TiltMode = TiltMode.HMDTilt;

        public AnimationCurve WalkMap;
        public AnimationCurve StrafeMap;
        public AnimationCurve RotateMap;
        public float CrouchThreshold = 0.9f;
        public float JumpThreshold = 0.9f;
        public float RunThreshold = 0.9f;

        [HideInInspector] public Vector3 PrimaryAnalog;
        [HideInInspector] public Vector3 SecondaryAnalog;
        [HideInInspector] public bool IsCrouching;
        [HideInInspector] public bool IsRunning;
        [HideInInspector] public bool IsJumping;
        [HideInInspector] public bool IsGliding;
        [HideInInspector] public bool IsFlying;

        [HideInInspector] public LocomotionMode LocomotionMode;
        [HideInInspector] public Transform HMD;

        public LocomotionControls LocomotionControls = new LocomotionControls();

        public LocomotionControls GetLocomotionControls()
        {
            var primaryAnalog = PrimaryAnalog;
            var secondaryAnalog = SecondaryAnalog;

            primaryAnalog.y = WalkMap.Evaluate(primaryAnalog.y);
            primaryAnalog.z = WalkMap.Evaluate(primaryAnalog.z);
            primaryAnalog.x = StrafeMap.Evaluate(primaryAnalog.x);
            secondaryAnalog.x = RotateMap.Evaluate(secondaryAnalog.x);

            var isWalking = Mathf.Abs(primaryAnalog.z) > 0f;
            var isStrafing = Mathf.Abs(primaryAnalog.x) > 0f;
            var isRotating = Mathf.Abs(secondaryAnalog.x) > 0f;

            if (RunMode == RunMode.Threshold)
                IsRunning = primaryAnalog.XZ().magnitude > RunThreshold;

            if (JumpMode == JumpMode.SecondaryAnalogY)
                IsJumping = secondaryAnalog.y > JumpThreshold;
            else if (JumpMode == JumpMode.SecondaryAnalogZ)
                IsJumping = secondaryAnalog.z > JumpThreshold;
            else if (JumpMode == JumpMode.PrimaryAnalogY)
                IsJumping = primaryAnalog.y > JumpThreshold;

            if (CrouchMode == CrouchMode.SecondaryAnalogY)
                IsCrouching = secondaryAnalog.y < -CrouchThreshold;
            else if (CrouchMode == CrouchMode.SecondaryAnalogZ)
                IsCrouching = secondaryAnalog.z < -CrouchThreshold;
            else if (CrouchMode == CrouchMode.PrimaryAnalogY)
                IsCrouching = primaryAnalog.y < -CrouchThreshold;

            if (GlideMode == GlideMode.WhileJumping)
                IsGliding = IsJumping;

            var anyLocomotionInput = isStrafing || isWalking || isRotating || IsRunning || IsJumping || IsCrouching || IsGliding;
            if (!anyLocomotionInput) return null;

            var moveAmount = new Vector2(isStrafing ? primaryAnalog.x : 0f,
                                         isWalking ? primaryAnalog.z : 0f);
            moveAmount = Vector2.ClampMagnitude(moveAmount, 1f);

            var rotateAmount = isRotating ? secondaryAnalog.x : 0f;
            LocomotionControls.RotateAmount = rotateAmount;

            var rotation = LocomotionMode == LocomotionMode.FirstPerson ?
                Quaternion.Euler(0f, HMD.rotation.eulerAngles.y, 0f) : HMD.rotation;

            var moveDirection = Vector3.zero;
            moveDirection += rotation * Vector3.forward * moveAmount.y;
            moveDirection += rotation * Vector3.right * moveAmount.x;
            if (IsFlying)
                moveDirection += rotation * Vector3.up * primaryAnalog.y;
            LocomotionControls.MoveDirection = moveDirection;

            LocomotionControls.Run = IsRunning;
            LocomotionControls.Jump = IsJumping;
            LocomotionControls.Crouch = IsCrouching;
            LocomotionControls.Glide = IsGliding;

            var tileSteering = 0f;
            if (TiltMode == TiltMode.HMDTilt)
            {
                var hmdTilt = HMD.InverseTransformDirection(Vector3.up).WithZ(0).normalized.x;
                tileSteering = Mathf.InverseLerp(.5f, -.5f, hmdTilt) * 2f - 1f;
            }
            LocomotionControls.TiltSteering = tileSteering;

            return LocomotionControls;
        }
    }
}

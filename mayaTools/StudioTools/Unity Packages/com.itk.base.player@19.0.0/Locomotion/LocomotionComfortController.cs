using System.Collections;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("A controller that changes the vignette based on locomotion state/events.")]
    public class LocomotionComfortController : DependBehavior
    {
        [Depend(Flags = DependFlags.Sibling)] public PresenceLocomotion PresenceLocomotion;
        [Depend] public Vignette Vignette;

        public float NoneFOV = 120f;
        public float LowFOV = 65f;
        public float MediumFOV = 55f;
        public float HighFOV = 40f;

        public float MoveTimeout = 0.5f;
        public float MinTransitionFactor = 0.025f;
        public float MaxTransitionFactor = 0.075f;

        float lastMovedTime = 0;

        protected override void Start()
        {
            base.Start();
            PresenceLocomotion.MovedSmooth.AddListener(OnMovedSmooth);
        }

        void OnMovedSmooth()
        {
            lastMovedTime = Time.time;
        }

        private void Update()
        {
            var desiredVignetteFOV = NoneFOV;
            if (Time.time - lastMovedTime < MoveTimeout)
            {
                desiredVignetteFOV = Mathf.Min(desiredVignetteFOV, GetVignetteFOV(PresenceLocomotion.UserLocomotionPreferences.ComfortPreferences.MovingVignette));
                if (PresenceLocomotion.CharacterController.enabled &&
                    PresenceLocomotion.Mode > LocomotionMode.None &&
                    !PresenceLocomotion.CharacterController.isGrounded)
                    desiredVignetteFOV = Mathf.Min(desiredVignetteFOV, GetVignetteFOV(PresenceLocomotion.UserLocomotionPreferences.ComfortPreferences.AirVignette));
            }

            // TODO factor in more things like rotation, movement speed, etc.
            // TODO make this framerate independent
            var transitionFactor = Mathf.Lerp(MinTransitionFactor, MaxTransitionFactor, PresenceLocomotion.UserLocomotionPreferences.ComfortPreferences.VignetteResponsiveness);
            Vignette.VignetteFieldOfView = Mathf.Lerp(Vignette.VignetteFieldOfView, desiredVignetteFOV, transitionFactor);
        }

        private float GetVignetteFOV(VignettePreference vignettePreference)
        {
            switch (vignettePreference)
            {
                case VignettePreference.VignetteLow:
                    return LowFOV;
                case VignettePreference.VignetteMedium:
                    return MediumFOV;
                case VignettePreference.VignetteHigh:
                    return HighFOV;
                default:
                    return NoneFOV;
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(LocomotionComfortController))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<LocomotionComfortController> { }
#endif
    }
}

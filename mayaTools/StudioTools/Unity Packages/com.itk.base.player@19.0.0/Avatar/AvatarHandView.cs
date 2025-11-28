using UnityEditor;
using UnityEngine;

namespace ITK
{
    [AddComponentMenu("ITK/Base/Player/AvatarHandView")]
    [InspectorHelp("Represents the players hand visualization.",
                   "This visualization represents just the hand, not a full body avatar.\n")]
    public class AvatarHandView : DependBehavior
    {
        public Chirality Chirality;
        [Depend(FilterMethodName = nameof(FilterHandSkeleton))] public HandSkeleton HandSkeleton;
        [Depend(Flags = DependFlags.Sibling)] public Renderer Renderer;
        public Color OutlinePinchColor = Color.white;
        public Color OutlineGlowColor = Color.white;
        public bool SystemHighlight = false;
        public float MaxOpacity = 0.8f;

        public FilterParameters ConfidenceFilterParameters;
        protected Filter<float> ConfidenceFilter;

        public bool ArModeEnabled = false;

        private Color initialOutlineColor, initialOutlineGlowColor;
        public Vector3 WristFadeOffset = new Vector3(0.045f, 0, 0);
        public float WristRange = 0.06f;
        private Vector3 wristPosition;
        private Vector3 pinchPosition;

        bool FilterHandSkeleton(HandSkeleton hand) => hand.Chirality == Chirality;

        protected override void Start()
        {
            base.Start();
            initialOutlineColor = Renderer.material.GetColor("_OutlineColor");
            initialOutlineGlowColor = Renderer.material.GetColor("_OutlineGlowColor");

            ConfidenceFilter = ConfidenceFilterParameters != null ? ConfidenceFilterParameters.CreateFilter<float>() : Filters.Identity<float>();
        }


        void LateUpdate()
        {
            pinchPosition = HandSkeleton.StablePinch.position;
            wristPosition = HandSkeleton.Wrist.TransformPoint(WristFadeOffset);
            var pinchStrength = HandSkeleton.PinchStrength(Digit.Index);
            var opactiy = ConfidenceFilter(HandSkeleton.Confidence, Time.deltaTime);
            Renderer.enabled = opactiy > 0.1f;
            Renderer.material.SetFloat("_Opacity", Mathf.Lerp(0f, MaxOpacity, opactiy));
            Renderer.material.SetFloat("_OutlineOpacity", ArModeEnabled ? 1.0f : opactiy);
            Renderer.material.SetVector("_PinchPosition", pinchPosition);
            Renderer.material.SetVector("_WristPosition", wristPosition);
            Renderer.material.SetFloat("_WristRange", WristRange);

            if (SystemHighlight)
            {
                Renderer.material.SetColor("_OutlineColor", OutlineGlowColor);
                Renderer.material.SetFloat("_OutlineIntensity", 1f);
            }
            else
            {
                Renderer.material.SetColor("_OutlineColor", initialOutlineColor);
                Renderer.material.SetFloat("_OutlineIntensity", 1f);
            }

            if (HandSkeleton.IsPinching(Digit.Index))
            {
                Renderer.material.SetColor("_OutlineGlowColor", OutlinePinchColor);
                Renderer.material.SetFloat("_OutlineGlowIntensity", pinchStrength);
            }
            else
            {
                Renderer.material.SetColor("_OutlineGlowColor", initialOutlineGlowColor);
                Renderer.material.SetFloat("_OutlineGlowIntensity", pinchStrength);
            }
        }
#if UNITY_EDITOR
        void OnDrawGizmos()
        {
            Gizmos.color = Color.red;
            Gizmos.DrawSphere(wristPosition, 0.005f);
            Gizmos.color = Color.green;
            Gizmos.DrawSphere(pinchPosition, 0.005f);
        }
#endif

#if UNITY_EDITOR
        [CustomEditor(typeof(AvatarHandView))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<AvatarHandView> { }
#endif
    }
}

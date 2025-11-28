using UnityEditor;
using UnityEngine;

namespace ITK
{

    public enum AvatarGhostRenderMode
    {
        None,
        Tips,
        Hand,
    }

    [AddComponentMenu("ITK/Base/Player/AvatarGhostRenderModeSelector")]
    [InspectorHelp("Chooses which rendering modes to use for ghost hand rendering.")]
    public class AvatarGhostRenderModeSelector : DependBehavior
    {
        public Chirality Chirality = Chirality.Left;
        AvatarGhostRenderMode LastRenderMode;
        public AvatarGhostRenderMode RenderMode = AvatarGhostRenderMode.Hand;

        public AvatarGhostView HandView;
        public AvatarGhostView ThumbTip;
        public AvatarGhostView IndexTip;
        public AvatarGhostView MiddleTip;
        public AvatarGhostView RingTip;
        public AvatarGhostView PinkyTip;

        protected override void Start()
        {
            base.Start();
            ResetViews();
        }

        void Update()
        {
            if (RenderMode != LastRenderMode)
            {
                ResetViews();
                LastRenderMode = RenderMode;
            }
        }

        void ResetViews()
        {
            var tipMode = RenderMode == AvatarGhostRenderMode.Tips;
            var handMode = RenderMode == AvatarGhostRenderMode.Hand;
            HandView.enabled = handMode;
            HandView.GetComponent<Renderer>().enabled = handMode;

            ThumbTip.enabled = tipMode;
            ThumbTip.GetComponent<Renderer>().enabled = tipMode;
            IndexTip.enabled = tipMode;
            IndexTip.GetComponent<Renderer>().enabled = tipMode;
            MiddleTip.enabled = tipMode;
            MiddleTip.GetComponent<Renderer>().enabled = tipMode;
            RingTip.enabled = tipMode;
            RingTip.GetComponent<Renderer>().enabled = tipMode;
            PinkyTip.enabled = tipMode;
            PinkyTip.GetComponent<Renderer>().enabled = tipMode;
        }

        public void SetMaxOpacity(float opacity)
        {
            HandView.MaxOpacity = opacity;
            ThumbTip.MaxOpacity = opacity;
            IndexTip.MaxOpacity = opacity;
            MiddleTip.MaxOpacity = opacity;
            RingTip.MaxOpacity = opacity;
            PinkyTip.MaxOpacity = opacity;
        }

        public void SetRange(float min, float max)
        {
            HandView.MinDistance = min;
            ThumbTip.MinDistance = min;
            IndexTip.MinDistance = min;
            MiddleTip.MinDistance = min;
            RingTip.MinDistance = min;
            PinkyTip.MinDistance = min;

            HandView.MaxDistance = max;
            ThumbTip.MaxDistance = max;
            IndexTip.MaxDistance = max;
            MiddleTip.MaxDistance = max;
            RingTip.MaxDistance = max;
            PinkyTip.MaxDistance = max;
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(AvatarGhostRenderModeSelector))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<AvatarGhostRenderModeSelector> { }
#endif
    }
}

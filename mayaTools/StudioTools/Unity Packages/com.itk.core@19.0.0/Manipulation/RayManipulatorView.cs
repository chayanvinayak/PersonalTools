using System.Linq;
using UnityEngine;

namespace ITK
{
    public class RayManipulatorView : DependBehavior
    {
        [Depend] public HeadSkeleton Head;
        [SerializeField]
        bool showManipulatorButtons = true;
        [SerializeField]
        Manipulator manipulator = null;
        [SerializeField]
        LineRenderer rayRenderer = null;
        [SerializeField]
        Renderer pointRenderer = null;

        Vector3 targetPoint;

        Vector3[] positions = new Vector3[25];
        public float GazeRayAmount = 0.5f;
        public float GazeRayAmountMaxStretch = 0.5f;
        public float HandRayAmount = 0.85f;
        public float RayAmountMaxDistance = 2f;
        public float MinElasticStrength = 0.35f;
        public float MaxElasticStrength = 0.65f;
        public float ElasticDistanceMultiplier = 0.75f;

        float looseness = 0f;
        static Gradient inactiveGradient = null, assistGradient = null, hitGradient = null;

        protected override void Awake()
        {
            base.Awake();
            
            var inactive = new Color(0, 122f / 255f, 204f / 255f);
            var color = new Color(48f / 255, 140f / 255f, 191f / 255f); 
            if (inactiveGradient == null)
            {
                inactiveGradient = new Gradient();
                inactiveGradient.SetKeys(
                    new GradientColorKey[]
                    {
                        new GradientColorKey(inactive, 0.0f),
                        new GradientColorKey(color, 0.95f),
                        new GradientColorKey(Color.white, 1f),
                    }, 
                    new GradientAlphaKey[] 
                    {
                        new GradientAlphaKey(0.25f, 0),
                        new GradientAlphaKey(0.8f, .95f),
                        new GradientAlphaKey(0.5f, 1f),
                    }
                );
            }
            if (assistGradient == null)
            {
                assistGradient = new Gradient();
                assistGradient.SetKeys(
                    new GradientColorKey[]
                    {
                        new GradientColorKey(color, 0.0f),
                        new GradientColorKey(Color.white, 0.9f),
                        new GradientColorKey(Color.white, 1.0f),
                    },
                    new GradientAlphaKey[]
                    {
                        new GradientAlphaKey(0.25f, 0),
                        new GradientAlphaKey(0.9f, 0.95f),
                        new GradientAlphaKey(0.5f, 1f),
                    }
                );
            }
            if (hitGradient == null)
            {
                hitGradient = new Gradient();
                hitGradient.SetKeys(
                    new GradientColorKey[]
                    {
                        new GradientColorKey(color, 0.0f),
                        new GradientColorKey(Color.white, 0.8f),
                        new GradientColorKey(Color.white, 1.0f),
                    },
                    new GradientAlphaKey[]
                    {
                        new GradientAlphaKey(0.5f, 0),
                        new GradientAlphaKey(1f, 0.95f),
                        new GradientAlphaKey(0.5f, 1f),
                    }
                );
            }
        }

        protected override void Start()
        {
            base.Start();
            rayRenderer.material.color = showManipulatorButtons ? Color.white : Color.clear;
            rayRenderer.positionCount = positions.Length;
            if (manipulator == null) manipulator = GetComponent<Manipulator>();
        }
        
        void OnEnable()
        {
            looseness = 1.0f;
        }

        void LateUpdate()
        {
            var manpiulatorActive = manipulator.IsActive && manipulator.SupportedButtons != ManipulatorButtons.None;
            if (manpiulatorActive)
            {
                GazeRayAmount = Mathf.Clamp01(GazeRayAmount);

                var collisionDepth = manipulator.GetTargetCollisionDepth();
                bool prox = collisionDepth >= ElementCollisionDepth.Proximity;
                bool hit = collisionDepth >= ElementCollisionDepth.Hit;
                var captured = manipulator.IsCaptured;
                var assisted = manipulator.TargetAssisted;
                var unassistedHit = captured || hit && !assisted;
                var buttonPressed = manipulator.GetPressedButtons() != ManipulatorButtons.None;

                var loosenessChangePerSecond =    unassistedHit ? 4f :
                                               prox || assisted ? -4f :
                                                                  1f;

                looseness = Mathf.Clamp01(looseness + loosenessChangePerSecond * Time.deltaTime);

                // if (manpiulatorActive) Debug.Log($"prox={prox}, hit={hit}, captured={captured}, assisted={assisted}, lcps={loosenessChangePerSecond}, looseness={looseness}");
                var targetPosition = manipulator.TargetTransform.position;
                targetPoint = Vector3.Lerp(Vector3.Lerp(targetPoint,
                                                          targetPosition,
                                                          Mathf.Clamp(Vector3.Distance(targetPoint, targetPosition) * ElasticDistanceMultiplier, MinElasticStrength, MaxElasticStrength)),
                                             targetPosition,
                                             looseness);
                var scale = transform.localScale;
                var s = hit ? 1f :
                        prox ? 0.75f :
                               0.25f;
                var target2eye = (targetPoint - Head.CenterEye.position).magnitude;
                var distanceScale = Mathf.Lerp(0.1f, 1f, target2eye);
                scale.x = scale.y = s * distanceScale;
                transform.localScale = scale;
                pointRenderer.transform.position = targetPoint;
                pointRenderer.transform.localScale = Vector3.one * (buttonPressed ? 0.03f : 0.02f) * distanceScale;

                var isGaze = manipulator.HasAllTags(ManipulatorTags.Gaze);
                var p0 = manipulator.transform.position;
                var distance = Vector3.Distance(p0, targetPoint);
                var p1 = p0 + manipulator.transform.forward * distance / 3;
                var p2 = p0 + manipulator.transform.forward * distance * 2 / 3;
                var p3 = targetPoint;
                var rayAmount = isGaze ? GazeRayAmount : HandRayAmount;
                rayAmount *= isGaze ? Mathf.Clamp01(Vector3.Distance(p0 + manipulator.transform.forward * distance, p3) / GazeRayAmountMaxStretch) : 1.0f;
                rayAmount *= Mathf.Clamp01(distance / RayAmountMaxDistance);
                for (var i = 0; i < positions.Length; ++i)
                {
                    var time = (1.0f - rayAmount) + rayAmount * i / (positions.Length - 1);
                    positions[i] = GetPoint(p0, p1, p2, p3, time);
                }
                rayRenderer.SetPositions(positions);

                rayRenderer.colorGradient = unassistedHit ? hitGradient :
                                                 assisted ? assistGradient :
                                                            inactiveGradient;

                var pointColor = rayRenderer.colorGradient.Evaluate(1.0f);
                if (buttonPressed) pointColor.a = 1f;
                pointRenderer.material.color = pointColor;
            }
            rayRenderer.enabled = manpiulatorActive;
            pointRenderer.enabled = manpiulatorActive;
        }
        public static Vector3 GetPoint(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, float t)
        {
            t = Mathf.Clamp01(t);
            float oneMinusT = 1f - t;
            return
                oneMinusT * oneMinusT * oneMinusT * p0 +
                3f * oneMinusT * oneMinusT * t * p1 +
                3f * oneMinusT * t * t * p2 +
                t * t * t * p3;
        }
    }
}


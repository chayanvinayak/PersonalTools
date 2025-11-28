using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum SkeletalFrame
    {
        Root,

        // Torso
        Hips,
        SpineLower,
        SpineMiddle,
        SpineUpper,
        Chest,
        LeftClavicle,
        RightClavicle,
        Neck,

        // Head
        HeadPivot,
        LeftEye,
        CenterEye,
        RightEye,

        // Left Leg
        LeftHip,
        LeftKnee,
        LeftAnkle,
        LeftToe,
        LeftToeTip,

        // Right Leg
        RightHip,
        RightKnee,
        RightAnkle,
        RightToe,
        RightToeTip,

        // Left Arm
        LeftShoulder,
        LeftElbow,

        // Left Hand
        LeftHandWrist,
        LeftHandPalm,
        LeftHandStablePinch,
        LeftHandThumbMetacarpal,
        LeftHandThumbProximal,
        LeftHandThumbIntermediate,
        LeftHandThumbDistal,
        LeftHandThumbTip,
        LeftHandIndexProximal,
        LeftHandIndexIntermediate,
        LeftHandIndexDistal,
        LeftHandIndexTip,
        LeftHandMiddleProximal,
        LeftHandMiddleIntermediate,
        LeftHandMiddleDistal,
        LeftHandMiddleTip,
        LeftHandRingProximal,
        LeftHandRingIntermediate,
        LeftHandRingDistal,
        LeftHandRingTip,
        LeftHandPinkyMetacarpal,
        LeftHandPinkyProximal,
        LeftHandPinkyIntermediate,
        LeftHandPinkyDistal,
        LeftHandPinkyTip,

        // Right Arm
        RightShoulder,
        RightElbow,

        // Right Hand
        RightHandWrist,
        RightHandPalm,
        RightHandStablePinch,
        RightHandThumbMetacarpal,
        RightHandThumbProximal,
        RightHandThumbIntermediate,
        RightHandThumbDistal,
        RightHandThumbTip,
        RightHandIndexProximal,
        RightHandIndexIntermediate,
        RightHandIndexDistal,
        RightHandIndexTip,
        RightHandMiddleProximal,
        RightHandMiddleIntermediate,
        RightHandMiddleDistal,
        RightHandMiddleTip,
        RightHandRingProximal,
        RightHandRingIntermediate,
        RightHandRingDistal,
        RightHandRingTip,
        RightHandPinkyMetacarpal,
        RightHandPinkyProximal,
        RightHandPinkyIntermediate,
        RightHandPinkyDistal,
        RightHandPinkyTip,

        COUNT,
        NONE = -1
    }

    [AddComponentMenu("ITK/Base/Player/Skeleton")]
    [InspectorHelp("Provides an API on top of a human body Skeleton.",
                   "From here you can access parts of the sub-skeleton and dig down into different transforms.\n\n" +
                   "Skeleton is able to convert between a SkeletonFrame and any bone transform.")]
    public class Skeleton : DependBehavior, ISupportDependCaching
    {
        public bool EnableDebugVisuals = false;
        public bool EnableRecording = true;

        [Depend(Flags = DependFlags.Children)] public Transform Root;
        [Depend(Flags = DependFlags.Descendant)] public HeadSkeleton Head;
        [Depend(Flags = DependFlags.Descendant)] public TorsoSkeleton Torso;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Sibling, FilterMethodName = nameof(FilterLeft))] public ChiralSkeleton Left;
        [Depend(Flags = DependFlags.Descendant | DependFlags.Sibling, FilterMethodName = nameof(FilterRight))] public ChiralSkeleton Right;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterLeftArm))] public ArmSkeleton LeftArm;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterRightArm))] public ArmSkeleton RightArm;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterLeftLeg))] public LegSkeleton LeftLeg;
        [Depend(Flags = DependFlags.Descendant, FilterMethodName = nameof(FilterRightLeg))] public LegSkeleton RightLeg;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public DebugVisualizer DebugVisualizer;
        [Depend(Flags = DependFlags.DefaultComponent | DependFlags.Optional)] public EventRecorder EventRecorder;
        [Depend(Flags = DependFlags.Parent)] public Transform TrackingSpace;

        public FilterParameters PinchDistanceFilter;
        public float WristVelocityCutoff = 1.5f;
        public float WristMovingThreshold = 0.1f;

        public float DebugVisualsDistance = 1.5f;

        [InspectorProperty]
        public Vector3 DebugVisualsOffset => (Torso ? Torso.forward : Vector3.forward) * DebugVisualsDistance;

        protected override void Start()
        {
            base.Start();
            if (EventRecorder) EventRecorder.AddTypeHandler(SkeletonRecording.EventType, SkeletonRecording.FromJson, this.PlaybackSkeleton);
        }

        bool FilterLeft(ChiralSkeleton skeleton) => skeleton.Chirality == Chirality.Left;
        bool FilterRight(ChiralSkeleton skeleton) => skeleton.Chirality == Chirality.Right;
        bool FilterLeftArm(ArmSkeleton skeleton) => skeleton.Chirality == Chirality.Left;
        bool FilterRightArm(ArmSkeleton skeleton) => skeleton.Chirality == Chirality.Right;
        bool FilterLeftLeg(LegSkeleton skeleton) => skeleton.Chirality == Chirality.Left;
        bool FilterRightLeg(LegSkeleton skeleton) => skeleton.Chirality == Chirality.Right;

        public void PlaybackSkeleton(object e)
        {
            var skeletonEvent = e as SkeletonRecording;
            skeletonEvent.To(this);
        }

        public ChiralSkeleton Chiral(Chirality chirality)
        {
            return chirality == Chirality.Left  ? Left :
                   chirality == Chirality.Right ? Right :
                                                  null;
        }

        public Pose ConvertTrackingSpace(Pose worldPose, Transform otherTrackingSpace) =>
            TrackingSpace.TransformPose(otherTrackingSpace.InverseTransformPose(worldPose));

        public Vector3 ConvertTrackingSpace(Vector3 worldPosition, Transform otherTrackingSpace) =>
            TrackingSpace.TransformPoint(otherTrackingSpace.InverseTransformPoint(worldPosition));

        public Quaternion ConvertTrackingSpace(Quaternion worldRotation, Transform otherTrackingSpace) =>
            TrackingSpace.TransformRotation(otherTrackingSpace.InverseTransformRotation(worldRotation));

        public void BindSkeletalFrame(SkeletalFrame frame, Transform transform, Transform relativeToTrackingSpace)
        {
            BindSkeletalFrame(frame, transform.ToWorldPose(), relativeToTrackingSpace);
        }

        public void BindSkeletalFrame(SkeletalFrame frame, Pose worldPose, Transform relativeToTrackingSpace)
        {
            BindSkeletalFrame(frame, ConvertTrackingSpace(worldPose, relativeToTrackingSpace));
        }

        public void BindSkeletalFrame(SkeletalFrame frame, Pose worldPose)
        {
            GetTransform(frame).SetPositionAndRotation(worldPose.position, worldPose.rotation);
        }

        private void Update()
        {

            if (EnableDebugVisuals && DebugVisualizer)
            {
                DebugVisualizer.DrawHeirarchy(transform, Color.magenta, DebugVisualsOffset);
            }

            if (EnableRecording && EventRecorder && EventRecorder.IsRecording)
            {
                EventRecorder.RecordEvent(SkeletonRecording.EventType, SkeletonRecording.From(this));
            }
        }


        public Transform GetTransform(SkeletalFrame frame)
        {
            switch (frame)
            {
                case SkeletalFrame.Root:
                    return Root;
                case SkeletalFrame.Hips:
                    return Torso.Hips;
                case SkeletalFrame.SpineLower:
                    return Torso.SpineLower;
                case SkeletalFrame.SpineMiddle:
                    return Torso.SpineMiddle;
                case SkeletalFrame.SpineUpper:
                    return Torso.SpineUpper;
                case SkeletalFrame.Chest:
                    return Torso.Chest;
                case SkeletalFrame.LeftClavicle:
                    return Torso.LeftClavicle;
                case SkeletalFrame.RightClavicle:
                    return Torso.RightClavicle;
                case SkeletalFrame.Neck:
                    return Torso.Neck;
                case SkeletalFrame.HeadPivot:
                    return Head.Pivot;
                case SkeletalFrame.LeftEye:
                    return Head.LeftEye;
                case SkeletalFrame.CenterEye:
                    return Head.CenterEye;
                case SkeletalFrame.RightEye:
                    return Head.RightEye;
                case SkeletalFrame.LeftHip:
                    return LeftLeg.Hip;
                case SkeletalFrame.LeftKnee:
                    return LeftLeg.Knee;
                case SkeletalFrame.LeftAnkle:
                    return LeftLeg.Ankle;
                case SkeletalFrame.LeftToe:
                    return LeftLeg.Toe;
                case SkeletalFrame.LeftToeTip:
                    return LeftLeg.ToeTip;
                case SkeletalFrame.RightHip:
                    return RightLeg.Hip;
                case SkeletalFrame.RightKnee:
                    return RightLeg.Knee;
                case SkeletalFrame.RightAnkle:
                    return RightLeg.Ankle;
                case SkeletalFrame.RightToe:
                    return RightLeg.Toe;
                case SkeletalFrame.RightToeTip:
                    return RightLeg.ToeTip;
                case SkeletalFrame.LeftShoulder:
                    return LeftArm.Shoulder;
                case SkeletalFrame.LeftElbow:
                    return LeftArm.Elbow;
                case SkeletalFrame.LeftHandWrist:
                    return LeftArm.Hand.Wrist;
                case SkeletalFrame.LeftHandPalm:
                    return LeftArm.Hand.Palm;
                case SkeletalFrame.LeftHandStablePinch:
                    return LeftArm.Hand.StablePinch;
                case SkeletalFrame.LeftHandThumbMetacarpal:
                    return LeftArm.Hand.Thumb.Metacarpal;
                case SkeletalFrame.LeftHandThumbProximal:
                    return LeftArm.Hand.Thumb.Proximal;
                case SkeletalFrame.LeftHandThumbIntermediate:
                    return LeftArm.Hand.Thumb.Intermediate;
                case SkeletalFrame.LeftHandThumbDistal:
                    return LeftArm.Hand.Thumb.Distal;
                case SkeletalFrame.LeftHandThumbTip:
                    return LeftArm.Hand.Thumb.Tip;
                case SkeletalFrame.LeftHandIndexProximal:
                    return LeftArm.Hand.Index.Proximal;
                case SkeletalFrame.LeftHandIndexIntermediate:
                    return LeftArm.Hand.Index.Intermediate;
                case SkeletalFrame.LeftHandIndexDistal:
                    return LeftArm.Hand.Index.Distal;
                case SkeletalFrame.LeftHandIndexTip:
                    return LeftArm.Hand.Index.Tip;
                case SkeletalFrame.LeftHandMiddleProximal:
                    return LeftArm.Hand.Middle.Proximal;
                case SkeletalFrame.LeftHandMiddleIntermediate:
                    return LeftArm.Hand.Middle.Intermediate;
                case SkeletalFrame.LeftHandMiddleDistal:
                    return LeftArm.Hand.Middle.Distal;
                case SkeletalFrame.LeftHandMiddleTip:
                    return LeftArm.Hand.Middle.Tip;
                case SkeletalFrame.LeftHandRingProximal:
                    return LeftArm.Hand.Ring.Proximal;
                case SkeletalFrame.LeftHandRingIntermediate:
                    return LeftArm.Hand.Ring.Intermediate;
                case SkeletalFrame.LeftHandRingDistal:
                    return LeftArm.Hand.Ring.Distal;
                case SkeletalFrame.LeftHandRingTip:
                    return LeftArm.Hand.Ring.Tip;
                case SkeletalFrame.LeftHandPinkyMetacarpal:
                    return LeftArm.Hand.Pinky.Metacarpal;
                case SkeletalFrame.LeftHandPinkyProximal:
                    return LeftArm.Hand.Pinky.Proximal;
                case SkeletalFrame.LeftHandPinkyIntermediate:
                    return LeftArm.Hand.Pinky.Intermediate;
                case SkeletalFrame.LeftHandPinkyDistal:
                    return LeftArm.Hand.Pinky.Distal;
                case SkeletalFrame.LeftHandPinkyTip:
                    return LeftArm.Hand.Pinky.Tip;
                case SkeletalFrame.RightShoulder:
                    return RightArm.Shoulder;
                case SkeletalFrame.RightElbow:
                    return RightArm.Elbow;
                case SkeletalFrame.RightHandWrist:
                    return RightArm.Hand.Wrist;
                case SkeletalFrame.RightHandPalm:
                    return RightArm.Hand.Palm;
                case SkeletalFrame.RightHandStablePinch:
                    return RightArm.Hand.StablePinch;
                case SkeletalFrame.RightHandThumbMetacarpal:
                    return RightArm.Hand.Thumb.Metacarpal;
                case SkeletalFrame.RightHandThumbProximal:
                    return RightArm.Hand.Thumb.Proximal;
                case SkeletalFrame.RightHandThumbIntermediate:
                    return RightArm.Hand.Thumb.Intermediate;
                case SkeletalFrame.RightHandThumbDistal:
                    return RightArm.Hand.Thumb.Distal;
                case SkeletalFrame.RightHandThumbTip:
                    return RightArm.Hand.Thumb.Tip;
                case SkeletalFrame.RightHandIndexProximal:
                    return RightArm.Hand.Index.Proximal;
                case SkeletalFrame.RightHandIndexIntermediate:
                    return RightArm.Hand.Index.Intermediate;
                case SkeletalFrame.RightHandIndexDistal:
                    return RightArm.Hand.Index.Distal;
                case SkeletalFrame.RightHandIndexTip:
                    return RightArm.Hand.Index.Tip;
                case SkeletalFrame.RightHandMiddleProximal:
                    return RightArm.Hand.Middle.Proximal;
                case SkeletalFrame.RightHandMiddleIntermediate:
                    return RightArm.Hand.Middle.Intermediate;
                case SkeletalFrame.RightHandMiddleDistal:
                    return RightArm.Hand.Middle.Distal;
                case SkeletalFrame.RightHandMiddleTip:
                    return RightArm.Hand.Middle.Tip;
                case SkeletalFrame.RightHandRingProximal:
                    return RightArm.Hand.Ring.Proximal;
                case SkeletalFrame.RightHandRingIntermediate:
                    return RightArm.Hand.Ring.Intermediate;
                case SkeletalFrame.RightHandRingDistal:
                    return RightArm.Hand.Ring.Distal;
                case SkeletalFrame.RightHandRingTip:
                    return RightArm.Hand.Ring.Tip;
                case SkeletalFrame.RightHandPinkyMetacarpal:
                    return RightArm.Hand.Pinky.Metacarpal;
                case SkeletalFrame.RightHandPinkyProximal:
                    return RightArm.Hand.Pinky.Proximal;
                case SkeletalFrame.RightHandPinkyIntermediate:
                    return RightArm.Hand.Pinky.Intermediate;
                case SkeletalFrame.RightHandPinkyDistal:
                    return RightArm.Hand.Pinky.Distal;
                case SkeletalFrame.RightHandPinkyTip:
                    return RightArm.Hand.Pinky.Tip;
                default:
                    return null;
            }
        }

#if UNITY_EDITOR
        void OnDrawGizmos()
        {
            Gizmos.color = Color.yellow;
            DrawSkeletonGizmos(transform);
        }

        void DrawSkeletonGizmos(Transform transform)
        {
            for (var i = 0; i < transform.childCount; ++i)
            {
                var child = transform.GetChild(i);
                Gizmos.DrawLine(transform.position, child.transform.position);
                DrawSkeletonGizmos(child);
            }
        }
#endif

#if UNITY_EDITOR
        [CustomEditor(typeof(Skeleton))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<Skeleton>
        {
            const string SESSION_KEY = "ITK_Skeleton_Recording";
            public override void OnInspectorGUI()
            {
                base.OnInspectorGUI();

                if (Application.isPlaying)
                {
                    if (GUILayout.Button("Capture Recording"))
                    {
                        var recording = SkeletonRecording.From(Target);
                        SessionState.SetString(SESSION_KEY, JsonUtility.ToJson(recording));
                    }
                }

                var json = SessionState.GetString(SESSION_KEY, string.Empty);
                if (!string.IsNullOrEmpty(json))
                {
                    if (GUILayout.Button("Apply Recording"))
                    {
                        // need to materialize depend properties before we can apply them.
                        Depend.InjectStart(Target);
                        Depend.InjectStart(Target.Head);
                        Depend.InjectStart(Target.Left);
                        Depend.InjectStart(Target.Left.Arm);
                        Depend.InjectStart(Target.Left.Hand);
                        Depend.InjectStart(Target.Right);
                        Depend.InjectStart(Target.Right.Arm);
                        Depend.InjectStart(Target.Right.Hand);

                        var recording = SkeletonRecording.FromJson(json);
                        recording.To(Target);
                    }
                }
            }
        }

#endif
    }
}

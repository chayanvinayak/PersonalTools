using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{

    [Serializable]
    public struct SnapshotInfo
    {
        [ExtendedScriptableObject]
        public HandSnapshot Snapshot;
        public Transform WristRelativeTo;
        [Range(0f, 1f)]
        public float Weight;
        public HandFrameFlags Mask;

        public SnapshotInfo(HandSnapshot snapshot = null, Transform wristRelativeTo = null, HandFrameFlags mask = HandFrameFlags.All)
        {
            Snapshot = snapshot;
            WristRelativeTo = wristRelativeTo;
            Weight = 1f;
            Mask = mask;
        }
    }

    public enum HandSnapshotSlot
    {
        Virtual,
        Ghost,
    }

    [InspectorHelp("Controls the HandSkeleton bone poses",
                   "Give HandSnapshots, it combines them and applies them to the skeleton bones.")]
    public class HandSkeletonController : DependBehavior
    {
        [Depend(Flags = DependFlags.Sibling)] public HandSkeleton HandSkeleton;
        public Chirality Chirality;

        public SnapshotInfo TrackingSnapshotInfo = new SnapshotInfo(null);
        public SnapshotInfo OverrideSnapshotInfo = new SnapshotInfo(null);
        public SnapshotInfo GhostSnapshotInfo = new SnapshotInfo(null);
        public SnapshotInfo RecordingSnapshotInfo = new SnapshotInfo(null);
        public bool ExcludeRecordingFromOverride = false;
        public bool UnsetSnapshotsEveryframe = true; // this ensures overrides are only made as long as they're set each frame

        [HideInInspector]
        public HandSnapshot LastTrackingSnapshot; // a copy of the last tracking snapshot we updated to
        [HideInInspector]
        public Transform LastTrackingWristRelativeTo;
        [HideInInspector]
        public HandSnapshot FlattenedTrackingSnapshot;

        [HideInInspector]
        public HandSnapshot VirtualSnapshot; // OverrideSnapshot applies on top of the tracking snapshot to produce this, otherwise it's just a copy of tracking
        [HideInInspector]
        public Transform VirtualWristRelativeTo;
        [HideInInspector]
        public HandSnapshot FlattenedVirtualSnapshot; // all world space poses

        [HideInInspector]
        public HandSnapshot GhostSnapshot; // GhostSnapshot applies on top of the tracking snapshot to produce this, otherwise it's just a copy of tracking
        [HideInInspector]
        public Transform GhostWristRelativeTo;
        [HideInInspector]
        public HandSnapshot FlattenedGhostSnapshot; // all world space poses

        public bool HandsHaveDiverged { get; private set; } = false;
        public float HandDivergence { get; private set; }
        public float HandDivergenceThreshold = 0.005f;

        public Transform TrackingSpace => HandSkeleton.Skeleton.TrackingSpace;

        public UnityEvent BeforeOverrideSnapshot;
        public float TrackingConfidenceThreshold = 0.1f;


        bool gotSnapshotThisFrame = false;

        protected override void Start()
        {
            base.Start();
            LastTrackingSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            LastTrackingSnapshot.Chirality = Chirality;
            FlattenedTrackingSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            FlattenedTrackingSnapshot.Chirality = Chirality;
            VirtualSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            VirtualSnapshot.Chirality = Chirality;
            FlattenedVirtualSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            FlattenedVirtualSnapshot.Chirality = Chirality;
            GhostSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            GhostSnapshot.Chirality = Chirality;
            FlattenedGhostSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
            FlattenedGhostSnapshot.Chirality = Chirality;
        }

        void Update()
        {
            if (TrackingSnapshotInfo.Snapshot != null && TrackingSnapshotInfo.Snapshot.HandConfidence > TrackingConfidenceThreshold)
            {
                // always do weight = 1.0f for tracking, so just copy instead of lerp.
                TrackingSnapshotInfo.Snapshot.CopyTo(LastTrackingSnapshot);
                LastTrackingWristRelativeTo = TrackingSnapshotInfo.WristRelativeTo;
                gotSnapshotThisFrame = true;
            }
            HandSnapshot.FlattenToWorldPoses(LastTrackingSnapshot, LastTrackingWristRelativeTo, FlattenedTrackingSnapshot);

            // tracking has been established - something may want to provide an override
            BeforeOverrideSnapshot?.Invoke();

            bool handsMayHaveDiverged = false;
            if (OverrideSnapshotInfo.Snapshot != null)
            {
                if (ExcludeRecordingFromOverride)
                    OverrideSnapshotInfo.Mask &= ~RecordingSnapshotInfo.Mask;
                VirtualWristRelativeTo = OverrideSnapshotInfo.WristRelativeTo;

                HandSnapshot.Lerp(LastTrackingSnapshot, OverrideSnapshotInfo.Snapshot, OverrideSnapshotInfo.Weight, OverrideSnapshotInfo.Mask, VirtualSnapshot,
                    LastTrackingWristRelativeTo, VirtualWristRelativeTo, VirtualWristRelativeTo);
                gotSnapshotThisFrame = true;
                handsMayHaveDiverged = true;
            }
            else
            {
                LastTrackingSnapshot.CopyTo(VirtualSnapshot);
                VirtualWristRelativeTo = LastTrackingWristRelativeTo;
            }
            HandSnapshot.FlattenToWorldPoses(VirtualSnapshot, VirtualWristRelativeTo, FlattenedVirtualSnapshot);

            if (gotSnapshotThisFrame)
                ApplyFlattenedSnapshotToSkeleton(FlattenedVirtualSnapshot);

            if (GhostSnapshotInfo.Snapshot != null)
            {
                if (ExcludeRecordingFromOverride)
                    GhostSnapshotInfo.Mask &= ~RecordingSnapshotInfo.Mask;
                GhostWristRelativeTo = GhostSnapshotInfo.WristRelativeTo;
                HandSnapshot.Lerp(LastTrackingSnapshot, GhostSnapshotInfo.Snapshot, GhostSnapshotInfo.Weight, GhostSnapshotInfo.Mask, GhostSnapshot,
                    LastTrackingWristRelativeTo, GhostWristRelativeTo, GhostWristRelativeTo);
                handsMayHaveDiverged = true;
            }
            else
            {
                LastTrackingSnapshot.CopyTo(GhostSnapshot);
                GhostWristRelativeTo = LastTrackingWristRelativeTo;
            }
            HandSnapshot.FlattenToWorldPoses(GhostSnapshot, GhostWristRelativeTo, FlattenedGhostSnapshot);

            if (handsMayHaveDiverged &&
                FlattenedVirtualSnapshot.GetBinding(HandFrame.Wrist, out var virtualWrist) &&
                FlattenedGhostSnapshot.GetBinding(HandFrame.Wrist, out var ghostWrist))
            {
                HandDivergence = (ghostWrist.Pose.position - virtualWrist.Pose.position).magnitude;
                HandsHaveDiverged = HandDivergence > HandDivergenceThreshold;
            }


            // if we didn't get any snapshots then force the confidence to zero.
            if (!gotSnapshotThisFrame)
            {
                HandSkeleton.Confidence = 0f;
                ResetFingerConfidience();
            }
            gotSnapshotThisFrame = false; // reset for next frame

            // Must be set every frame
            if (UnsetSnapshotsEveryframe)
            {
                TrackingSnapshotInfo.Snapshot = null;
                OverrideSnapshotInfo.Snapshot = null;
                GhostSnapshotInfo.Snapshot = null;
            }
        }

        void ApplyFlattenedSnapshotToSkeleton(HandSnapshot flattenedSnapshot)
        {
            if (HandSkeleton.Chirality != flattenedSnapshot.Chirality) Debug.LogError("Snapshot/hand chirality miss-match");

            HandSkeleton.Wrist.localScale = Vector3.one * flattenedSnapshot.WristScale;
            foreach (var binding in flattenedSnapshot.Bindings)
            {
                var frame = binding.HandFrame;
                if (frame < HandFrame.Wrist || frame >= HandFrame.COUNT) continue;

                var framexform = HandSkeleton.GetTransform(frame);
                if (framexform)
                {
                    framexform.SetWorldPose(binding.Pose);
                }
            }

            HandSkeleton.Confidence = flattenedSnapshot.HandConfidence;

            // ensure it's zero if not set by snapshot
            ResetFingerConfidience();

            foreach (var fingerConf in flattenedSnapshot.FingerConfidences)
            {
                var finger = HandSkeleton.GetFinger(fingerConf.Digit);
                finger.Confidence = Mathf.Max(finger.Confidence, fingerConf.Confidence);
            }
        }


        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void RecordFull()
        {
            if (RecordingSnapshotInfo.Snapshot != null)
            {
                RecordSnapshot(RecordingSnapshotInfo.Snapshot, RecordingSnapshotInfo.WristRelativeTo, RecordingSnapshotInfo.Mask);
#if UNITY_EDITOR
                EditorUtility.SetDirty(RecordingSnapshotInfo.Snapshot);
#endif
            }
        }


        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void RecordUpdate()
        {
            if (RecordingSnapshotInfo.Snapshot != null)
            {
                var tempSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
                RecordSnapshot(tempSnapshot, RecordingSnapshotInfo.WristRelativeTo, RecordingSnapshotInfo.Mask);
                HandSnapshot.Lerp(RecordingSnapshotInfo.Snapshot, tempSnapshot, 1f, RecordingSnapshotInfo.Mask, RecordingSnapshotInfo.Snapshot,
                    RecordingSnapshotInfo.WristRelativeTo, RecordingSnapshotInfo.WristRelativeTo, RecordingSnapshotInfo.WristRelativeTo);
#if UNITY_EDITOR
                EditorUtility.SetDirty(RecordingSnapshotInfo.Snapshot);
#endif
            }
        }

        private void ResetFingerConfidience()
        {
            HandSkeleton.GetFinger(Digit.Thumb).Confidence = 0f;
            HandSkeleton.GetFinger(Digit.Index).Confidence = 0f;
            HandSkeleton.GetFinger(Digit.Middle).Confidence = 0f;
            HandSkeleton.GetFinger(Digit.Ring).Confidence = 0f;
            HandSkeleton.GetFinger(Digit.Pinky).Confidence = 0f;
        }

        void RecordSnapshot(HandSnapshot snapshot, Transform wristRelativeTo, HandFrameFlags mask)
        {
            VirtualSnapshot.CopyTo(snapshot, mask);
            if (VirtualWristRelativeTo != wristRelativeTo)
            {
                var index = snapshot.Bindings.FindIndex(0, (b) => b.HandFrame == HandFrame.Wrist);
                if (index >= 0)
                {
                    var wristBinding = snapshot.Bindings[index];
                    wristBinding.Pose = HandSnapshot.EnsureTransform(wristRelativeTo).InverseTransformPose(HandSnapshot.EnsureTransform(VirtualWristRelativeTo).TransformPose(wristBinding.Pose));
                    snapshot.Bindings[index] = wristBinding;
                }
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandSkeletonController))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandSkeletonController> { }
#endif
    }
}

using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public struct SnapshotRecordingInfo
    {
        public HandRecording SnapshotRecording;
        public Transform WristRelativeTo;
        public HandFrameFlags Mask;

        public SnapshotRecordingInfo(HandRecording recording = null, Transform wristRelativeTo = null, HandFrameFlags mask = HandFrameFlags.All)
        {
            SnapshotRecording = recording;
            WristRelativeTo = wristRelativeTo;
            Mask = mask;
            playbackHead = 0f;
            recordHead = 0f;
        }

        private float playbackHead;
        public HandSnapshot Snapshot(float deltaTime, HandSnapshot output, bool loopRecording, bool smoothPlayback) {
            playbackHead += deltaTime;
            return SnapshotRecording != null ? SnapshotRecording.SnapshotForTime(playbackHead, loopRecording, smoothPlayback, output) : null;
        }

        private float recordHead;
        public void RecordSnapshot(float deltaTime, HandSnapshot input, float confidenceThreshold) {
            if (SnapshotRecording != null && input.HandConfidence >= confidenceThreshold) {
                SnapshotRecording.AddSnapshotAtTime(input, recordHead);
            }
            recordHead += deltaTime; // update after so the SO first frame starts at time zero
        }

        public void ResetForRecording() {
            recordHead = 0;
            SnapshotRecording.Reset(); // wipe the bindings
        }

        public void ResetForPlayback() {
            playbackHead = 0;
        }
    }

    public enum HandRecordingPlaybackMode
    {
        None,
        Tracking,
        Override,
        Ghost,
    }

    [InspectorHelp("Drives updating of the handSkeletonController based on a handRecording",
                   "Due to handskeleton depend conflicts, instatiate any tutorial hands at runtime")]
    public class HandRecordingController : DependBehavior
    {
        [Depend(Flags=DependFlags.Sibling)] public HandSkeletonController HandSkeletonController;

        [Header("Playback")]
        [Tooltip("Determines which snapshot to playback into.")]
        public HandRecordingPlaybackMode PlaybackMode = HandRecordingPlaybackMode.Ghost;
        public float PlaybackSpeed = 1.0f;
        public SnapshotRecordingInfo PlaybackRecording = new SnapshotRecordingInfo(null);
        [Tooltip("Whether playback will begin on Start()")]
        public bool BeginPlaybackImmediately = true;
        [Tooltip("If false we will pause the playback at its last frame")]
        public bool LoopPlayback = true;
        [Tooltip("Smooth lerps between, false creates a stop motion effect")]
        public bool SmoothPlayback = true;

        [Header("Recording")]
        public SnapshotRecordingInfo SavedRecording = new SnapshotRecordingInfo(null);
        [Tooltip("Framerate to record at. Playback frames will be lerped between so recording below 72fps is actually better for capturing less jitter")]
        public int MaxRecordingFPS = 24; // assume playback is at frame rate (72)
        [Tooltip("Frames below this confidence value [0,1] will be ignored in saving to recording")]
        [Range(0f,1f)] public float ConfidenceThreshold = 0.2f;


        protected override void Start()
        {
            base.Start();

            if (BeginPlaybackImmediately) BeginPlayback();
        }

        /* previously created hand recording -> handSkeletonController (virtual hand override) */

        bool playingBack = false;
        void Update()
        {
            if (PlaybackRecording.SnapshotRecording != null && playingBack) {
                var overrideSnapshot = PlaybackRecording.Snapshot(Time.deltaTime * PlaybackSpeed, TempSnapshot(), LoopPlayback, SmoothPlayback);
                switch (PlaybackMode)
                {
                    case HandRecordingPlaybackMode.None:
                        break;
                    case HandRecordingPlaybackMode.Tracking:
                        HandSkeletonController.TrackingSnapshotInfo.Snapshot = overrideSnapshot;
                        HandSkeletonController.TrackingSnapshotInfo.WristRelativeTo = PlaybackRecording.WristRelativeTo;
                        HandSkeletonController.TrackingSnapshotInfo.Mask = PlaybackRecording.Mask;
                        break;
                    case HandRecordingPlaybackMode.Override:
                        HandSkeletonController.OverrideSnapshotInfo.Snapshot = overrideSnapshot;
                        HandSkeletonController.OverrideSnapshotInfo.WristRelativeTo = PlaybackRecording.WristRelativeTo;
                        HandSkeletonController.OverrideSnapshotInfo.Mask = PlaybackRecording.Mask;
                        break;
                    case HandRecordingPlaybackMode.Ghost:
                        HandSkeletonController.GhostSnapshotInfo.Snapshot = overrideSnapshot;
                        HandSkeletonController.GhostSnapshotInfo.WristRelativeTo = PlaybackRecording.WristRelativeTo;
                        HandSkeletonController.GhostSnapshotInfo.Mask = PlaybackRecording.Mask;
                        break;
                }
            }
        }

        /* handSkeletonController (real time tracking / any overrides applied in update) -> save to a hand recording SO */

        bool recording = false;
        float timeSinceLastFrame = 0;
        void LateUpdate()
        {
            if (SavedRecording.SnapshotRecording != null && recording) {
                timeSinceLastFrame += Time.deltaTime;
                if (timeSinceLastFrame >= (1f / MaxRecordingFPS)) {
                    forceRefreshTempSnapshot = true; // recreate every time otherwise the SO is cached and does not update
                    HandSkeletonController.RecordingSnapshotInfo.Snapshot = TempSnapshot();
                    HandSkeletonController.RecordFull();
                    SavedRecording.RecordSnapshot(timeSinceLastFrame, HandSkeletonController.RecordingSnapshotInfo.Snapshot, ConfidenceThreshold);
                    timeSinceLastFrame = 0;
                }
            }
        }

        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void BeginRecording()
        {
            forceRefreshTempSnapshot = true;
            recording = true;
            timeSinceLastFrame = 0; // first frame will technically lag for a delay of 1/MaxRecordingFPS
            SavedRecording.ResetForRecording();
            HandSkeletonController.RecordingSnapshotInfo.WristRelativeTo = SavedRecording.WristRelativeTo;
            HandSkeletonController.RecordingSnapshotInfo.Mask = SavedRecording.Mask;
        }

        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void StopRecording()
        {
            recording = false;
            SavedRecording.ResetForPlayback();
#if UNITY_EDITOR
            EditorUtility.SetDirty(SavedRecording.SnapshotRecording);
#endif
        }

        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void BeginPlayback()
        {
            forceRefreshTempSnapshot = true;
            playingBack = true;
            PlaybackRecording.ResetForPlayback();
            HandSkeletonController.OverrideSnapshotInfo.WristRelativeTo = PlaybackRecording.WristRelativeTo;
            HandSkeletonController.OverrideSnapshotInfo.Mask = PlaybackRecording.Mask;
        }

        [InspectorAction(Flags = EditorPlayModeFlags.Playing)]
        public void StopPlayback()
        {
            playingBack = false;
        }

        private bool forceRefreshTempSnapshot = true;
        private HandSnapshot tempSnapshot;
        private HandSnapshot TempSnapshot()
        {
            if (tempSnapshot == null || forceRefreshTempSnapshot) {
                tempSnapshot = ScriptableObject.CreateInstance<HandSnapshot>();
                tempSnapshot.SetConfidence(1f);
                forceRefreshTempSnapshot = false;
            }
            return tempSnapshot;
        }

        void OnApplicationQuit()
        {
            if (recording) {
                StopRecording();
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandRecordingController))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandRecordingController> { }
#endif
    }
}

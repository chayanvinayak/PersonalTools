using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public struct HandSnapshotEvent
    {
        public float Time;
        public float WristScale;
        public List<HandFrameBinding> Bindings; // order should be parent before child

        public HandSnapshotEvent(float time, float wristScale, List<HandFrameBinding> bindings)
        {
            Time = time;
            WristScale = wristScale;
            Bindings = bindings;
        }
    }

    public class RecordingComparer : IComparer<HandSnapshotEvent>
    {
        public int Compare(HandSnapshotEvent f1, HandSnapshotEvent f2)
        {
            return Comparer<float>.Default.Compare(f1.Time, f2.Time);
        }
    }

    [CreateAssetMenu(fileName = "HandRecording", menuName = "ITK/Hand Recording")]
    public class HandRecording : ScriptableObject
    {
        public Chirality Chirality;
        public List<HandSnapshotEvent> SnapshotsInTime = new List<HandSnapshotEvent>();

        /* Utility */

        public void Reset()
        {
            SnapshotsInTime.Clear();
        }

        public void CopyTo(HandRecording recording)
        {
            if (this == recording) return;
            recording.Chirality = Chirality;
            recording.SnapshotsInTime.Clear();
            recording.SnapshotsInTime.AddRange(SnapshotsInTime);
        }

        // conversion to and from
        public static HandRecording FromSingleSnapshot(HandSnapshot snapshot) {
            var handRecording = CreateInstance<HandRecording>();
            // 1 snapshot at time 0
            handRecording.SnapshotsInTime.Add(new HandSnapshotEvent() { Time = 0f, WristScale = snapshot.WristScale, Bindings = snapshot.Bindings });
            handRecording.Chirality = snapshot.Chirality;
            return handRecording;
        }

        public HandSnapshot LossyConvertToSnapshot() {
            var snapshot = CreateInstance<HandSnapshot>();
            return SnapshotsInTime != null ? SnapshotFromEventIdx(0, snapshot) : null;
        }

        public HandRecording Clone()
        {
            var recording = CreateInstance<HandRecording>();
            CopyTo(recording);
            return recording;
        }

        // TODO: abstract HandSnapshot's FlipChirality to operate on purely a list of bindings so HandRecording can use it too

        private HandSnapshot SnapshotFromEventIdx(int idx, HandSnapshot output) {
            output.Chirality = Chirality;
            output.Bindings = SnapshotsInTime[idx].Bindings;
            output.WristScale = SnapshotsInTime[idx].WristScale;
            return output;
        }

        private HandSnapshot startSnapshot;
        private HandSnapshot StartSnapshot() {
            if (startSnapshot == null) {
                startSnapshot = CreateInstance<HandSnapshot>();
                startSnapshot.SetConfidence(1f);
                startSnapshot.Chirality = Chirality;
            }
            return startSnapshot;
        }

        private HandSnapshot endSnapshot;
        private HandSnapshot EndSnapshot() {
            if (endSnapshot == null) {
                endSnapshot = CreateInstance<HandSnapshot>();
                endSnapshot.SetConfidence(1f);
                endSnapshot.Chirality = Chirality;
            }
            return endSnapshot;
        }


        /* Getting and Setting for the snapshotList */

        public HandSnapshot SnapshotForTime(float time, bool loop, bool smooth, HandSnapshot output) {
            if (SnapshotsInTime.Count == 0) return null;
            if (SnapshotsInTime.Count == 1) return SnapshotFromEventIdx(0, output);

            // We assume float order increases monotonically and T_0 == 0. Could move this to a priority queue / something similar if we wanted
            var duration = SnapshotsInTime[SnapshotsInTime.Count-1].Time;
            if (time > duration) {
                if (loop) {
                    time %= duration;
                } else {
                    time = duration;
                }
            }

            int idx = SnapshotsInTime.BinarySearch(new HandSnapshotEvent() { Bindings = null, WristScale = 1f, Time = time }, new RecordingComparer());
            if (idx >= 0) {
                // found index, just return the snapshot at this index (unlikely)
                return SnapshotFromEventIdx(idx, output);
            } else {
                // idx is bitwise compliment of the next largest snapshot
                int tailIdx = ~idx;
                int headIdx = tailIdx - 1;
                if (tailIdx >= SnapshotsInTime.Count || tailIdx == 0) {
                    // this likely means our assumption about monotonic increasing was broken
                    Debug.LogError("Snapshot Recording idx unexpectedly out of range" + tailIdx + " " + time);
                    return SnapshotFromEventIdx(0, output);
                }

                if (!smooth) {
                    return SnapshotFromEventIdx(tailIdx, output);
                }

                HandSnapshot.Lerp(SnapshotFromEventIdx(headIdx, StartSnapshot()),
                                  SnapshotFromEventIdx(tailIdx, EndSnapshot()),
                                  (time-SnapshotsInTime[headIdx].Time) / (SnapshotsInTime[tailIdx].Time-SnapshotsInTime[headIdx].Time),
                                  HandFrameFlags.All,
                                  output,
                                  null, null, null);
                return output;
            }
        }

        public void AddSnapshotAtTime(HandSnapshot snapshot, float time) {
            if (SnapshotsInTime.Count == 0) {
                Chirality = snapshot.Chirality;
            }

            // todo: could verify time is greater than current end time? validate method could be helpful
            SnapshotsInTime.Add(new HandSnapshotEvent(time, snapshot.WristScale, snapshot.Bindings));
        }
    }
}

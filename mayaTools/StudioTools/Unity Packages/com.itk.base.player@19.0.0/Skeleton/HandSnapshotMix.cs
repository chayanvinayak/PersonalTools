using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public struct HandSnapshotMixItem
    {
        [ExtendedScriptableObject]
        public HandSnapshot Snapshot;
        [Range(0f, 1f)]
        public float Weight;
    }

    [CreateAssetMenu(fileName = "HandSnapshotMix", menuName = "ITK/Hand Snapshot Mix")]
    public class HandSnapshotMix : ScriptableObject
    {
        public List<HandSnapshotMixItem> Snapshots = new List<HandSnapshotMixItem>();
        [ExtendedScriptableObject]
        public HandSnapshot MixedOutput;


        public Chirality Chirality => Snapshots.Count > 0 && Snapshots[0].Snapshot ? Snapshots[0].Snapshot.Chirality : Chirality.Left;

        [InspectorAction]
        public void MixOutput()
        {
            if (MixedOutput == null)
            {
                MixedOutput = CreateInstance<HandSnapshot>();
                MixedOutput.name = name + "_output";
                MixedOutput.hideFlags = HideFlags.DontSave;
            }

            // reset chirality
            MixedOutput.Chirality = Chirality;
            GetCombinedSnapshot(MixedOutput);
#if UNITY_EDITOR
            EditorUtility.SetDirty(MixedOutput);
#endif
        }

        public HandSnapshotMix Clone()
        {
            var clone = CreateInstance<HandSnapshotMix>();
            clone.Snapshots.AddRange(Snapshots);
            return clone;
        }

        public void GetCombinedSnapshot(HandSnapshot snapshot)
        {
            var initialChirality = snapshot.Chirality;
            foreach (var item in Snapshots)
            {
                if (!item.Snapshot) continue;
                if (item.Snapshot.Chirality != initialChirality)
                {
                    Debug.LogError("Chirality miss-match - can only mix like-Chirality snapshots. Consider using FlipChirality().");
                }

                if (item.Weight > 0f)
                    HandSnapshot.Lerp(snapshot, item.Snapshot, item.Weight, HandFrameFlags.All, snapshot, null, null, null /* a mix assumes all snapshots are relative to the same transform */);
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(HandSnapshotMix))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<HandSnapshotMix>
        {
            public override bool RequiresConstantRepaint()
            {
                return true;
            }

            public override void OnInspectorGUI()
            {
                base.OnInspectorGUI();
                // mix continuously while the inspector is open.
                Target.MixOutput();
            }
        }
#endif
    }
}

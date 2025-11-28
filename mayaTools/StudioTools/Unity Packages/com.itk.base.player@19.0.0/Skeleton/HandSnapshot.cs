using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public struct HandFrameBinding
    {
        public HandFrame HandFrame; // shouldn't include the wrist
        public Pose Pose; // relative to the this handframe parent
    }

    [Serializable]
    public struct FingerConfidence
    {
        public Digit Digit;
        public float Confidence; // 0 to 1
    }

    [CreateAssetMenu(fileName = "HandSnapshot", menuName = "ITK/Hand Snapshot")]
    public class HandSnapshot : ScriptableObject
    {
        public Chirality Chirality;

        public float WristScale = 1.0f;
        public List<HandFrameBinding> Bindings = new List<HandFrameBinding>(); // order should be parent before child
        public float HandConfidence;
        public List<FingerConfidence> FingerConfidences = new List<FingerConfidence>();

        public void Reset()
        {
            WristScale = 1.0f;
            Bindings.Clear();
            HandConfidence = 0f;
            FingerConfidences.Clear();
        }

        public void CopyTo(HandSnapshot snapshot, HandFrameFlags mask = HandFrameFlags.All)
        {
            if (this == snapshot) return;
            snapshot.Chirality = Chirality;
            snapshot.WristScale = WristScale;
            snapshot.Bindings.Clear();
            if (mask == HandFrameFlags.All)
            {
                snapshot.Bindings.AddRange(Bindings);
            }
            else
            {
                foreach (var binding in Bindings)
                {
                    var frameMaskBit = (HandFrameFlags)(1 << (int)binding.HandFrame);
                    if ((mask & frameMaskBit) == 0) continue;
                    snapshot.Bindings.Add(binding);
                }
            }
            snapshot.ConfidenceFrom(this);
        }

        public void SetConfidence(float confidence)
        {
            HandConfidence = confidence;
            for (int i = 0; i < FingerConfidences.Count; i++)
            {
                var conf = FingerConfidences[i];
                conf.Confidence = confidence;
                FingerConfidences[i] = conf;
            }
        }

        public void ConfidenceFrom(HandSnapshot snapshot)
        {
            HandConfidence = snapshot.HandConfidence;
            FingerConfidences.Clear();
            FingerConfidences.AddRange(snapshot.FingerConfidences);
        }

        public bool GetBinding(HandFrame frame, out HandFrameBinding binding)
        {
            var index = Bindings.FindIndex(0, (b) => b.HandFrame == frame);
            if (index < 0)
            {
                binding = default;
                return false;
            }

            binding = Bindings[index];
            return true;
        }

        static Quaternion wristRotationFixup = Quaternion.Euler(180, 0, 0);

        [InspectorAction]
        public void FlipChirality()
        {
            var plane = new Plane(Vector3.right, Vector3.zero);
            for (int i = 0; i < Bindings.Count; ++i)
            {
                var binding = Bindings[i];
                var position = binding.Pose.position;
                if (binding.HandFrame == HandFrame.Wrist)
                {
                    // reflect on plane
                    binding.Pose = binding.Pose.Reflected(plane);

                    // swap axis direction
                    binding.Pose.rotation *= wristRotationFixup;
                }
                else
                {
                    binding.Pose.position = -position;
                }

                Bindings[i] = binding;
            }

            Chirality = Chirality == Chirality.Left ? Chirality.Right : Chirality.Left;
        }

        public static Transform EnsureTransform(Transform t) => t == null ? SceneOrigin.Instance.transform : t;

        // converts poses relative to their parent in to poses relative to the world frame
        public static void FlattenToWorldPoses(HandSnapshot source, Transform referenceFrame, HandSnapshot destination)
        {
            source.CopyTo(destination);
            for (var i = 0; i < destination.Bindings.Count; ++i)
            {
                var binding = destination.Bindings[i];
                if (binding.HandFrame == HandFrame.Wrist)
                {
                    binding.Pose = EnsureTransform(referenceFrame).TransformPose(binding.Pose);
                }
                else
                {
                    var parent = HandSkeleton.GetParentFrame(binding.HandFrame);
                    var p = destination.Bindings.FindIndex(0, (b) => b.HandFrame == parent);
                    if (p >= 0)
                    {
                        binding.Pose.position *= destination.WristScale; // account for scale since we're in world space
                        binding.Pose = binding.Pose.GetTransformedBy(destination.Bindings[p].Pose);
                    }
                }

                destination.Bindings[i] = binding;
            }
        }

        public static void Lerp(HandSnapshot source1, HandSnapshot source2, float amount, HandFrameFlags mask, HandSnapshot output, Transform source1RelativeTo, Transform source2RelativeTo, Transform outputRelativeTo)
        {
            source1RelativeTo = EnsureTransform(source1RelativeTo);
            source2RelativeTo = EnsureTransform(source2RelativeTo);
            outputRelativeTo = EnsureTransform(outputRelativeTo);
            var sameRelativeTo = source1RelativeTo == source2RelativeTo && source2RelativeTo == outputRelativeTo;
            source1.CopyTo(output);
            if (amount >= 0.0f || !sameRelativeTo)
            {
                output.WristScale = FuncMath.LerpF(source1.WristScale, source2.WristScale, amount);
                foreach (var binding in source2.Bindings)
                {
                    var frameMaskBit = (HandFrameFlags)(1 << (int)binding.HandFrame);
                    if ((mask & frameMaskBit) == 0) continue;
                    var index = source1.Bindings.FindIndex(0, (b) => b.HandFrame == binding.HandFrame);
                    if (index < 0)
                    {
                        output.Bindings.Add(binding);
                    }
                    else
                    {
                        var pose1 = source1.Bindings[index].Pose;
                        var pose2 = binding.Pose;
                        if (!sameRelativeTo && binding.HandFrame == HandFrame.Wrist)
                        {
                            // the wrist is special since it's pose is relative to some reference frame
                            // while the other bones are local to their parent bone
                            // we need to convert to the wrist poses to the output frame

                            // unless all 3 transform are the same, none of them can be null
                            Debug.Assert(source1RelativeTo);
                            Debug.Assert(source2RelativeTo);
                            Debug.Assert(outputRelativeTo);

                            if (source1RelativeTo != outputRelativeTo)
                                pose1 = outputRelativeTo.InverseTransformPose(source1RelativeTo.TransformPose(pose1));
                            if (source2RelativeTo != outputRelativeTo)
                                pose2 = outputRelativeTo.InverseTransformPose(source2RelativeTo.TransformPose(pose2));
                        }

                        output.Bindings[index] = new HandFrameBinding()
                        {
                            HandFrame = binding.HandFrame,
                            Pose = FuncMath.LerpP(pose1, pose2, amount)
                        };
                    }
                }
                output.HandConfidence = FuncMath.LerpF(source1.HandConfidence, source2.HandConfidence, amount);

                foreach (var conf in source2.FingerConfidences)
                {
                    var index = source1.FingerConfidences.FindIndex(0, (c) => c.Digit == conf.Digit);
                    if (index < 0)
                    {
                        output.FingerConfidences.Add(conf);
                    }
                    else
                    {
                        output.FingerConfidences[index] = new FingerConfidence()
                        {
                            Digit = conf.Digit,
                            Confidence = FuncMath.LerpF(source1.FingerConfidences[index].Confidence, conf.Confidence, amount)
                        };
                    }
                }
            }
        }

        [InspectorAction]
        public void NormalizeOrder()
        {
            Bindings.Sort((a, b) => ((int)a.HandFrame).CompareTo((int)b.HandFrame));
#if UNITY_EDITOR
            EditorUtility.SetDirty(this);
#endif
        }

        public HandSnapshot Clone()
        {
            var snapshot = CreateInstance<HandSnapshot>();
            CopyTo(snapshot);
            return snapshot;
        }
    }
}

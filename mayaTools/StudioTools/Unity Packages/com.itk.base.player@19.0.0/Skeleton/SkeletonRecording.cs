using System;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class SkeletonRecording
    {
        public string[] FrameNames;
        public SerializedTransform[] Frames;

        public static string EventType = "Skeleton";
        public static SkeletonRecording FromJson(string json)
        {
            return JsonUtility.FromJson<SkeletonRecording>(json);
        }
        public static SkeletonRecording From(Skeleton skeleton)
        {
            var e = new SkeletonRecording();
            e.FrameNames = Enum.GetNames(typeof(SkeletalFrame));
            var frames = new List<SerializedTransform>(e.FrameNames.Length);
            for (var i = 0; i < (int)SkeletalFrame.COUNT; ++i)
            {
                frames.Add(SerializedTransform.From(skeleton.GetTransform((SkeletalFrame)i)));
            }
            e.Frames = frames.ToArray();
            return e;
        }

        public void To(Skeleton skeleton)
        {
            // match up the names so it's robust to reordering
            var currentNames = Enum.GetNames(typeof(SkeletalFrame));
            var fi = 0;
            foreach (var frameName in FrameNames)
            {
                if (fi >= Frames.Length) break;

                var index = Array.FindIndex(currentNames, (n) => n == frameName);
                var frame = skeleton.GetTransform((SkeletalFrame)index);
                if (frame != null)
                {
                    Frames[fi].To(frame);
                }
                fi++;
            }
        }
    }
}

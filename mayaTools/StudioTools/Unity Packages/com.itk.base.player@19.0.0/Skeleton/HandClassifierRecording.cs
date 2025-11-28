using System;
using System.Linq;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class HandClassifierRecording
    {
        public Chirality Chirality;
        public HandOrientation PalmOrientationFlags;
        public HandOrientation ThumbOrientationFlags;
        public HandShape Shape;

        public static string EventType = "HandClassifier";
        public static HandClassifierRecording FromJson(string json)
        {
            return JsonUtility.FromJson<HandClassifierRecording>(json);
        }
        public static HandClassifierRecording From(HandClassifier classifier)
        {
            var e = new HandClassifierRecording();
            e.Chirality = classifier.Hand.Chirality;
            e.PalmOrientationFlags = classifier.PalmOrientationFlags;
            e.ThumbOrientationFlags = classifier.ThumbOrientationFlags;
            e.Shape = classifier.Shape;
            return e;
        }
    }
}

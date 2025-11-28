using System;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class ManipulatorRecording
    {
        public int Id;
        public SerializedTransform Transform;
        public ManipulatorTags Tags;
        public ManipulatorButtons SupportedButtons;
        public ManipulatorButtonStrength ButtonStrength;

        public static string EventType = "Manipulator";
        public static ManipulatorRecording FromJson(string json)
        {
            return JsonUtility.FromJson<ManipulatorRecording>(json);
        }

        public static ManipulatorRecording From(Manipulator manipulator)
        {
            var e = new ManipulatorRecording();
            e.Id = manipulator.GetInstanceID();
            e.Transform = SerializedTransform.From(manipulator.transform);
            e.Tags = manipulator.Tags;
            e.SupportedButtons = manipulator.SupportedButtons;
            e.ButtonStrength = new ManipulatorButtonStrength()
            {
                Primary = manipulator.ButtonStrength.Primary,
                Secondary = manipulator.ButtonStrength.Secondary,
                Tertiary = manipulator.ButtonStrength.Tertiary,
            };
            return e;
        }

        public void To(Manipulator manipulator)
        {
            Transform.To(manipulator.transform);
            manipulator.RemoveTags(ManipulatorTags.All);
            manipulator.SetTags(Tags);
            manipulator.ButtonStrength = new ManipulatorButtonStrength()
            {
                Primary = ButtonStrength.Primary,
                Secondary = ButtonStrength.Secondary,
                Tertiary = ButtonStrength.Tertiary,
            };
        }
    }
}

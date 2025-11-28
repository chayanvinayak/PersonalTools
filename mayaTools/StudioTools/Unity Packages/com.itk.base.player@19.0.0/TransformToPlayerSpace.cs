using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum PlayerSpace
    {
        World,
        Tracking,
        Body,
        Player,
        HUD,
    }

    [AddComponentMenu("ITK/Player/TransformToPlayerSpace")]
    [InspectorHelp("Transforms a game object relative to a frame in player space")]
    public class TransformToPlayerSpace : BaseTransformTo
    {
        [Depend] public Player Player;
        public PlayerSpace Space = PlayerSpace.Tracking;

        public override Transform ReferenceTransform => Space switch
        {
            PlayerSpace.Tracking => Player.Locomotion.TrackingSpace,
            PlayerSpace.Body => Player.Skeleton.Torso.Chest.transform,
            PlayerSpace.Player => Player.transform,
            PlayerSpace.HUD => Player.Skeleton.Head.CenterEye,
            _ => SceneOrigin.Instance.transform,
        };


#if UNITY_EDITOR
        [CustomEditor(typeof(TransformToPlayerSpace))]
        [CanEditMultipleObjects]
        public new class Editor : ITKEditor<TransformToPlayerSpace> { }
#endif
    }
}

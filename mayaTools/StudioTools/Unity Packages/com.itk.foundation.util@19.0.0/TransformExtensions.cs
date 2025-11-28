using UnityEngine;

namespace ITK
{
    public static class TransformExtensions
    {
        /// <summary>
        /// Transforms rotation from local space to world space.
        /// </summary>
        /// <param name="t"></param>
        /// <param name="localRotation"></param>
        /// <returns></returns>
        public static Quaternion TransformRotation(this Transform t, Quaternion localRotation)
        {
            return t.rotation * localRotation;
        }

        /// <summary>
        /// Transforms rotation from world space to local space.
        /// </summary>
        /// <param name="t"></param>
        /// <param name="worldRotation"></param>
        /// <returns></returns>
        public static Quaternion InverseTransformRotation(this Transform t, Quaternion worldRotation)
        {
            return Quaternion.Inverse(t.rotation) * worldRotation;
        }

        public static Disc TransformDisc(this Transform t, Disc localDisc)
        {
            var s = t.lossyScale;
            return new Disc(t.TransformPoint(localDisc.Position), t.TransformVector(localDisc.Normal), localDisc.Radius * Mathf.Max(s.x, Mathf.Max(s.y, s.z)));
        }

       public static Transform FindRecursive(this Transform transform, string name)
       {
            if (transform.name == name)
                return transform;

            foreach (Transform child in transform)
            {
                var result = child.FindRecursive(name);
                if (result != null)
                    return result;
            }

            return null;
        }

        /// <summary>
        /// Transforms a Pose from world space into the local space of the Transform
        /// </summary>
        public static Pose InverseTransformPose(this Transform transform, Pose worldPose) => new Pose(transform.InverseTransformPoint(worldPose.position), transform.InverseTransformRotation(worldPose.rotation));

        /// <summary>
        /// Transforms a Pose from local space of the Transform into the world space
        /// </summary>
        public static Pose TransformPose(this Transform transform, Pose localPose) => new Pose(transform.TransformPoint(localPose.position), transform.TransformRotation(localPose.rotation));

        public static Pose ToWorldPose(this Transform transform) => new Pose(transform.position, transform.rotation);
        public static void SetWorldPose(this Transform transform, Pose worldPose) { transform.SetPositionAndRotation(worldPose.position, worldPose.rotation); }

        public static Pose ToLocalPose(this Transform transform) => new Pose(transform.localPosition, transform.localRotation);
        public static void SetLocalPose(this Transform transform, Pose localPose) { transform.localPosition = localPose.position; transform.localRotation = localPose.rotation; }



        public static void DestroyChildren(this Transform transform)
        {
            for (var i = transform.childCount - 1; i >= 0; --i)
            {
                Object.Destroy(transform.GetChild(i).gameObject);
            }
        }
    }
}

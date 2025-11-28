using UnityEngine;

namespace ITK
{
    public static class PoseExtensions
    {
        public static Pose Inverse(this Pose p)
        {
            return new Pose(-p.position, Quaternion.Inverse(p.rotation));
        }

        /// <summary>
        /// Returns the difference between the current pose and the other pose.
        /// </summary>
        public static Pose Difference(this Pose p, Pose other)
        {
            var inv = other.Inverse();
            return new Pose(inv.rotation * (p.position + inv.position), inv.rotation * p.rotation);
        }

        public static Pose Reflected(this Pose p, Plane plane)
        {
            return new Pose(2f * plane.ClosestPointOnPlane(p.position) - p.position,
                            Quaternion.LookRotation(Vector3.Reflect(p.forward, plane.normal), Vector3.Reflect(p.up, plane.normal)));
        }
    }
}

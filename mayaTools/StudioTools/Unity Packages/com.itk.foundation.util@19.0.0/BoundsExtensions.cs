
using UnityEngine;

namespace ITK
{
    public static class BoundsExtensions
    {
        // Like Expand, but not nessessarily equal on each side
        public static Bounds Thicken(this Bounds bounds, Thickness3 thickness)
        {
            bounds.SetMinMax(bounds.min - thickness.MinOffset, bounds.max + thickness.MaxOffset);
            return bounds;
        }

        public static Bounds Condense(this Bounds bounds, Thickness3 thickness)
        {
            bounds.SetMinMax(bounds.min + thickness.MinOffset, bounds.max - thickness.MaxOffset);
            return bounds;
        }

        public static Disc GetDisc(this Bounds bounds, BoxFace face)
        {
            var size = bounds.size;
            var center = bounds.center;
            switch (face)
            {
                case BoxFace.Left:
                    return new Disc(new Vector3(bounds.min.x, center.y, center.z), Vector3.left, new Vector2(size.z, size.y).magnitude / 2f);
                case BoxFace.Right:
                    return new Disc(new Vector3(bounds.max.x, center.y, center.z), Vector3.right, new Vector2(size.z, size.y).magnitude / 2f);
                case BoxFace.Bottom:
                    return new Disc(new Vector3(center.x, bounds.min.y, center.z), Vector3.down, new Vector2(size.x, size.z).magnitude / 2f);
                case BoxFace.Top:
                    return new Disc(new Vector3(center.x, bounds.max.y, center.z), Vector3.up, new Vector2(size.x, size.z).magnitude / 2f);
                case BoxFace.Front:
                     return new Disc(new Vector3(center.x, center.y, bounds.min.z), Vector3.back, new Vector2(size.x, size.y).magnitude / 2f);
                case BoxFace.Back:
                    return new Disc(new Vector3(center.x, center.y, bounds.max.z), Vector3.forward, new Vector2(size.x, size.y).magnitude / 2f);
                default:
                    throw new System.Exception("Unknown axis.");
            }
        }
    }
}

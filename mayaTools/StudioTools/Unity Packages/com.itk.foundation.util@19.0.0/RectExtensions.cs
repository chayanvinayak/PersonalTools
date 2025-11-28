using UnityEngine;

namespace ITK
{
    public static class RectExtensions
    {
        // Like Expand, but not nessessarily equal on each side
        public static Rect Thicken(this Rect rect, Thickness2 thickness)
        {
            return new Rect(rect.min - thickness.MinOffset, rect.size + thickness.SizeOffset);
        }

        public static Rect Condense(this Rect rect, Thickness2 thickness)
        {
            return new Rect(rect.min + thickness.MinOffset, rect.size - thickness.SizeOffset);
        }
    }
}

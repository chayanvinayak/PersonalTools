
using System;
using UnityEngine;

namespace ITK
{
    [Serializable]
    public class Thickness2
    {
        public float Left;
        public float Right;
        public float Bottom;
        public float Top;

        public Thickness2(float left, float right, float bottom, float top)
        {
            Left = left;
            Right = right;
            Bottom = bottom;
            Top = top;
        }

        public Thickness2(Vector2 minOffset, Vector2 maxOffset)
            : this(minOffset.x, maxOffset.x, minOffset.y, maxOffset.y) { }

        public Thickness2(float uniformThickness)
            : this(uniformThickness, uniformThickness, uniformThickness, uniformThickness) { }

        public Vector2 MinOffset => new Vector3(Left, Bottom);
        public Vector2 MaxOffset => new Vector3(Right, Top);
        public Vector2 SizeOffset => new Vector2(Left + Right, Bottom + Top);

        public static implicit operator Thickness2(Thickness3 thickness) => new Thickness2(thickness.MinOffset, thickness.MaxOffset);
        public static implicit operator Thickness3(Thickness2 thickness) => new Thickness3(thickness.MinOffset, thickness.MaxOffset);

        public override string ToString()
        {
            return $"Left: {Left} Right: {Right} Bottom: {Bottom} Top: {Top}";
        }
    }
}

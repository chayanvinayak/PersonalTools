
using System;
using UnityEngine;

namespace ITK
{
    public enum BoxFace
    {
        Left,
        Right,
        Bottom,
        Top,
        Front,
        Back
    }

    [Serializable]
    public class Thickness3
    {
        public float Left;
        public float Right;
        public float Bottom;
        public float Top;
        public float Front;
        public float Back;

        public Thickness3(float left, float right, float bottom, float top, float front, float back)
        {
            Left = left;
            Right = right;
            Bottom = bottom;
            Top = top;
            Front = front;
            Back = back;
        }

        public Thickness3(Vector3 minOffset, Vector3 maxOffset)
            : this(minOffset.x, maxOffset.x, minOffset.y, maxOffset.y, minOffset.z, maxOffset.z) {}

        public Thickness3(float uniformThickness)
            : this(uniformThickness, uniformThickness, uniformThickness, uniformThickness, uniformThickness, uniformThickness) { }

        public float FromFace(BoxFace face)
        {
            switch (face)
            {
                case BoxFace.Left:
                    return Left;
                case BoxFace.Right:
                    return Right;
                case BoxFace.Bottom:
                    return Bottom;
                case BoxFace.Top:
                    return Top;
                case BoxFace.Front:
                    return Front;
                case BoxFace.Back:
                    return Back;
                default:
                    return 0;
            }
        }

        public Vector3 MinOffset => new Vector3(Left, Bottom, Front);
        public Vector3 MaxOffset => new Vector3(Right, Top, Back);
        public Vector3 SizeOffset => new Vector3(Left + Right, Bottom + Top, Front + Back);

        public Thickness2 XAxis => new Thickness2(Back, Front, Bottom, Top);
        public Thickness2 YAxis => new Thickness2(Left, Right, Back, Front);
        public Thickness2 ZAxis => new Thickness2(Left, Right, Bottom, Top);
    }
}

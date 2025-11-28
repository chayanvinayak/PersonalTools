using UnityEngine;

namespace ITK
{
    public static class Vector2Extensions
    {
        /// <summary>
        /// returns 1/v
        /// </summary>
        /// <param name="v"></param>
        /// <returns></returns>
        public static Vector2 Inverse(this Vector2 v)
        {
            return new Vector2(1.0f / v.x, 1.0f / v.y);
        }

        /// <summary>
        /// Component wise division of two Vectors
        /// </summary>
        /// <param name="numerator"></param>
        /// <param name="denominator"></param>
        /// <returns></returns>
        public static Vector2 Divide(this Vector2 numerator, Vector2 denominator)
        {
            return new Vector2(numerator.x / denominator.x, numerator.y / denominator.y);
        }

        public static Vector2 WithX(this Vector2 v, float x)
        {
            v.x = x;
            return v;
        }

        public static Vector2 WithY(this Vector2 v, float y)
        {
            v.y = y;
            return v;
        }
        public static Vector3 WithZ(this Vector2 v, float z)
        {
            return new Vector3(v.x, v.y, z);
        }
        public static Vector2 With(this Vector2 v, Axis2D axis, float av)
        {
            switch (axis)
            {
                case Axis2D.X:
                    return v.WithX(av);
                case Axis2D.Y:
                    return v.WithY(av);
                default:
                    return v;
            }
        }

        public static Direction2D DominateDirection(this Vector2 v)
        {
            if (Mathf.Abs(v.x) > Mathf.Abs(v.y))
                return v.x > 0 ? Direction2D.Right : Direction2D.Left;
            else
                return v.y > 0 ? Direction2D.Up : Direction2D.Down;
        }
        public static Axis2D DominateAxis(this Vector2 v)
        {
            switch (DominateDirection(v))
            {
                case Direction2D.Up:
                case Direction2D.Down:
                    return Axis2D.Y;
                case Direction2D.Right:
                case Direction2D.Left:
                    return Axis2D.X;
                default:
                    return Axis2D.X;
            }
        }

        public static Vector2 ProjectTo(this Vector2 v, Axis2D axis)
        {
            switch (axis)
            {
                case Axis2D.X:
                    return new Vector2(v.x, 0f);
                case Axis2D.Y:
                    return new Vector2(0f, v.y);
                default:
                    return Vector2.zero;
            }
        }

        public static string ToDebugString(this Vector2 v)
        {
            return $"x: {v.x:F3} y: {v.y:F3}";
        }
    }
}

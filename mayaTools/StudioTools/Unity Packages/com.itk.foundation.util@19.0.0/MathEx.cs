using UnityEngine;

namespace ITK
{
    public static class MathEx
    {
        // should always be used when calling InverseLerpUnclamped to make sure we don't get a NaN
        public static bool TooClose(float a, float b, float c)
        {
            return Mathf.Abs(a - b) < 0.000001f && Mathf.Abs(b - c) < 0.000001f;
        }

        public static bool TooClose(float a, float b)
        {
            return Mathf.Abs(a - b) < 0.000001f;
        }

        static float InverseLerpUnclamped(float a, float b, float value)
        {
            var diffv = (value - a);
            var diffab = (b - a);
            return diffv / diffab;
        }

        public static float SafeInverseLerpUnclamped(float a, float b, float value, bool a_bigger_than_b, float fallbackIfAllEqualInsteadOfNaN)
        {
            var progress = InverseLerpUnclamped(a, b, value);
            if (float.IsNaN(progress)) return fallbackIfAllEqualInsteadOfNaN; // if a,b,value are the same
            if (float.IsInfinity(progress) && a_bigger_than_b) return -progress; // if a,b are the same and a>b
            return progress;
        }

        // Remaps positives range of floats to another positive range of floats
        public static float Remap(float from1, float to1, float from2, float to2, float value)
        {
            return Mathf.LerpUnclamped(from2, to2, InverseLerpUnclamped(from1, to1, value));
        }

        public static Vector4 ToVec4(this Quaternion q)
        {
            return new Vector4(q.x, q.y, q.z, q.w);
        }

        public static Quaternion ToQuat(this Vector4 v)
        {
            return new Quaternion(v.x, v.y, v.z, v.w);
        }

        // component-wise quaternion addition
        //  use at your own risk!
        public static Quaternion FastAdd(Quaternion lhs, Quaternion rhs)
        {
            return (lhs.ToVec4() + rhs.ToVec4()).ToQuat();
        }

        // component-wise quaternion subtraction
        //  use at your own risk!
        public static Quaternion FastSubtract(Quaternion lhs, Quaternion rhs)
        {
            return (lhs.ToVec4() - rhs.ToVec4()).ToQuat();
        }

        // Get the closest point on a given segment to an given point
        public static Vector3 GetClosestPointOnFiniteLine(Vector3 point, Vector3 line_start, Vector3 line_end)
        {
            Vector3 line_direction = (line_end - line_start);
            float line_length = line_direction.magnitude;
            Vector3 normalized = line_direction * (1f / line_length);

            float project_length = Mathf.Clamp(Vector3.Dot(point - line_start, normalized), 0f, line_length);

            return line_start + line_direction * project_length;
        }

        public static Axis2D ToAxis(Direction2D direction)
        {
            switch (direction)
            {
                case Direction2D.Up:
                    return Axis2D.Y;
                case Direction2D.Right:
                    return Axis2D.X;
                case Direction2D.Down:
                    return Axis2D.Y;
                case Direction2D.Left:
                    return Axis2D.X;
                default:
                    return Axis2D.X;
            }
        }
    }
}

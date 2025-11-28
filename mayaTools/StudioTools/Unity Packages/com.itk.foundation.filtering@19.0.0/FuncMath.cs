using System;
using System.Linq;
using UnityEngine;

namespace ITK
{
    public static class FuncMath
    {
        public delegate T Lerp<T>(T start, T end, float time);
        public delegate T BinaryOp<T>(T left, T right);
        public delegate T Scale<T>(T value, float scale);
        public delegate float Mag<T>(T value);

        // Cache instances of delegates so we don't allocate for each access.
        // We only really need these because C#'s type system isn't capable of expressing generic contraints for operator overloading.
        public static Lerp<float> LerpF = Mathf.LerpUnclamped;
        public static BinaryOp<float> SumF = (a, b) => a + b;
        public static BinaryOp<float> DiffF = (a, b) => a - b;
        public static Scale<float> ScaleF = (v, s) => v * s;
        public static Mag<float> MagF = (v) => Mathf.Abs(v);

        public static Lerp<Vector2> Lerp2 = Vector2.LerpUnclamped;
        public static BinaryOp<Vector2> Sum2 = (a, b) => a + b;
        public static BinaryOp<Vector2> Diff2 = (a, b) => a - b;
        public static Scale<Vector2> Scale2 = (v, s) => v * s;
        public static Mag<Vector2> Mag2 = (v) => v.magnitude;

        public static Lerp<Vector3> Lerp3 = Vector3.LerpUnclamped;
        public static BinaryOp<Vector3> Sum3 = (a, b) => a + b;
        public static BinaryOp<Vector3> Diff3 = (a, b) => a - b;
        public static Scale<Vector3> Scale3 = (v, s) => v * s;
        public static Mag<Vector3> Mag3 = (v) => v.magnitude;

        public static Lerp<Quaternion> LerpQ = Quaternion.SlerpUnclamped;
        public static BinaryOp<Quaternion> SumQ = (a, b) => b * a; // order matters, this means rotate by a then rotate the result by b
        public static BinaryOp<Quaternion> DiffQ = (a, b) => a * Quaternion.Inverse(b); // order matters, this means rotate by a then subtract the rotation of the result by b
        public static Scale<Quaternion> ScaleQ = (v, s) => Quaternion.SlerpUnclamped(Quaternion.identity, v, s);
        public static Mag<Quaternion> MagQ = (v) => (Vector3.Distance(Vector3.forward, v * Vector3.forward) +
                                                    Vector3.Distance(Vector3.up, v * Vector3.up) +
                                                    Vector3.Distance(Vector3.right, v * Vector3.right)) / 5.0f; // sum of distances moved under rotation for each axis, scale to ~1.0 max

        public static Lerp<Pose> LerpP = (a, b, t) => new Pose(Lerp3(a.position, b.position, t), LerpQ(a.rotation, b.rotation, t));
        public static BinaryOp<Pose> SumP = (a, b) => b.GetTransformedBy(a);
        public static BinaryOp<Pose> DiffP = (a, b) =>
        {
            var inv = new Pose(-b.position, Quaternion.Inverse(b.rotation));
            return new Pose(inv.rotation * (a.position + inv.position), inv.rotation * a.rotation);
        };
        public static Scale<Pose> ScaleP = (v, s) => new Pose(Scale3(v.position, s), ScaleQ(v.rotation, s));
        public static Mag<Pose> MagP = (v) => LerpF(Mag3(new Vector3()), MagQ(v.rotation), 0.5f);
    }

    public static class FuncMath<T>
    {
        public static T Zero
        {
            get
            {
                var type = typeof(T);
                return type == typeof(Quaternion) ? (T)(object)Quaternion.identity :
                                                    default(T);
            }
        }

        public static FuncMath.Lerp<T> Lerp
        {
            get
            {
                var type = typeof(T);
                return type == typeof(float)      ? FuncMath.LerpF as FuncMath.Lerp<T> :
                       type == typeof(Vector2)    ? FuncMath.Lerp2 as FuncMath.Lerp<T> :
                       type == typeof(Vector3)    ? FuncMath.Lerp3 as FuncMath.Lerp<T> :
                       type == typeof(Quaternion) ? FuncMath.LerpQ as FuncMath.Lerp<T> :
                       type == typeof(Pose)       ? FuncMath.LerpP as FuncMath.Lerp<T> :
                                                    null;
            }
        }

        public static FuncMath.BinaryOp<T> Sum
        {
            get
            {
                var type = typeof(T);
                return type == typeof(float)      ? FuncMath.SumF as FuncMath.BinaryOp<T> :
                       type == typeof(Vector2)    ? FuncMath.Sum2 as FuncMath.BinaryOp<T> :
                       type == typeof(Vector3)    ? FuncMath.Sum3 as FuncMath.BinaryOp<T> :
                       type == typeof(Quaternion) ? FuncMath.SumQ as FuncMath.BinaryOp<T> :
                       type == typeof(Pose)       ? FuncMath.SumP as FuncMath.BinaryOp<T> :
                                                    null;
            }
        }
        public static FuncMath.BinaryOp<T> Difference
        {
            get
            {
                var type = typeof(T);
                return type == typeof(float)      ? FuncMath.DiffF as FuncMath.BinaryOp<T> :
                       type == typeof(Vector2)    ? FuncMath.Diff2 as FuncMath.BinaryOp<T> :
                       type == typeof(Vector3)    ? FuncMath.Diff3 as FuncMath.BinaryOp<T> :
                       type == typeof(Quaternion) ? FuncMath.DiffQ as FuncMath.BinaryOp<T> :
                       type == typeof(Pose)       ? FuncMath.DiffP as FuncMath.BinaryOp<T> :
                                                    null;
            }
        }

        public static FuncMath.Scale<T> Scale
        {
            get
            {
                var type = typeof(T);
                return type == typeof(float)      ? FuncMath.ScaleF as FuncMath.Scale<T> :
                       type == typeof(Vector2)    ? FuncMath.Scale2 as FuncMath.Scale<T> :
                       type == typeof(Vector3)    ? FuncMath.Scale3 as FuncMath.Scale<T> :
                       type == typeof(Quaternion) ? FuncMath.ScaleQ as FuncMath.Scale<T> :
                       type == typeof(Pose)       ? FuncMath.ScaleP as FuncMath.Scale<T> :
                                                    null;
            }
        }

        public static FuncMath.Mag<T> Magnitude
        {
            get
            {
                var type = typeof(T);
                return type == typeof(float)      ? FuncMath.MagF as FuncMath.Mag<T> :
                       type == typeof(Vector2)    ? FuncMath.Mag2 as FuncMath.Mag<T> :
                       type == typeof(Vector3)    ? FuncMath.Mag3 as FuncMath.Mag<T> :
                       type == typeof(Quaternion) ? FuncMath.MagQ as FuncMath.Mag<T> :
                       type == typeof(Pose)       ? FuncMath.MagP as FuncMath.Mag<T> :
                                                    null;
            }
        }
    }
}

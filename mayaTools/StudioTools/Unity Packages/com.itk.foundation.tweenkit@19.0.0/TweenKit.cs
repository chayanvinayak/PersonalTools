using System;
using System.Collections;
using System.Linq;
using UnityEngine;

namespace ITK
{
    public enum EasingEnum
    {
        Linear,
        Accelerate,
        Decelerate,
        Snake,
    }

    public class Easing
    {
        public static Func<float, float> From(EasingEnum easingEnum)
        {
            switch (easingEnum)
            {
                case EasingEnum.Accelerate:
                    return Accelerate(2f);
                case EasingEnum.Decelerate:
                    return Decelerate(2f);
                case EasingEnum.Snake:
                    return Snake;
                case EasingEnum.Linear:
                default:
                    return Linear;
            }
        }

        public static Func<float, float> From(AnimationCurve curve)
        {
            return (progress) => curve.Evaluate(progress);
        }


        public static Func<float, float> Accelerate(float power)
        {
            return (progress) => Mathf.Pow(progress, power);
        }

        public static Func<float, float> Decelerate(float power)
        {
            return (progress) => 1.0f - Mathf.Pow(1.0f - progress, power);
        }

        public static float Snake(float progress)
        {
            return 1.0f - (Mathf.Cos(progress * Mathf.PI) / 2.0f + 0.5f);
        }

        public static Func<float, float> Linear = (progress) => progress;
        public static Func<float, float> PingPong = (progress) => Mathf.PingPong(progress, 0.5f) * 2.0f;

        public static Func<float, float> Repeat(int count)
        {
            return (progress) => Mathf.Repeat(progress * (float)count, 1.0f / (float)count);
        }

        public static Func<float, float> Compose(Func<float, float> easing1, Func<float, float> easing2)
        {
            return (progress) => easing2(easing1(progress));
        }

        public static Func<float, float> Compose(params Func<float, float>[] easing)
        {
            return (progress) =>
            {
                for (int i = 0; i < easing.Length; ++i)
                {
                    progress = easing[i](progress);
                }
                return progress;
            };
        }
    }

    public abstract class Tweener<T>
    {
        abstract public T Lerp(T from, T to, float progress);
        abstract public T Difference(T to, T from);
    }

    public class Tween<T> : IEnumerator
    {
        private float duration;
        private bool loopForever;
        private Func<float, float> ease;
        private Func<T, T, float, T> lerp;
        private Action<T> apply;
        private T from;
        private T to;
        private float beginTime;
        private T current;

        public Tween(T from, T to, float duration, Func<T, T, float, T> lerp, Action<T> apply)
        {
            this.duration = duration;
            this.loopForever = false;
            this.ease = Easing.Linear;
            this.lerp = lerp;
            this.apply = apply;
            this.from = from;
            this.to = to;
            this.beginTime = -1;
        }

        object IEnumerator.Current => null; // always just call back next frame

        bool IEnumerator.MoveNext()
        {
            if (beginTime < 0f) beginTime = Time.time; // start animation
            var elapsedTime = Time.time - beginTime;
            var progress = elapsedTime / duration;
            if (loopForever) progress = Mathf.Repeat(progress, 1.0f);
            progress = Mathf.Clamp01(progress);
            progress = this.ease(progress);
            current = this.lerp(from, to, progress);
            apply(current);
            return loopForever || elapsedTime < duration;
        }

        void IEnumerator.Reset()
        {
            beginTime = Time.time;
            current = from;
        }

        public Tween<T> Ease(EasingEnum ease)
        {
            return this.Ease(Easing.From(ease));
        }

        public Tween<T> Ease(AnimationCurve ease)
        {
            return this.Ease(Easing.From(ease));
        }

        public Tween<T> Ease(Func<float, float> ease)
        {
            if (this.ease == Easing.Linear)
            {
                // no need to compose if it's already linear
                this.ease = ease;
            }
            else
            {
                this.ease = Easing.Compose(this.ease, ease);
            }
            return this;
        }

        public Tween<T> Apply(Action<T> apply)
        {
            this.apply = apply;
            return this;
        }

        public Tween<T> LoopForever(bool loop = true)
        {
            this.loopForever = loop;
            return this;
        }

        public Tween<T> Repeat(int count)
        {
            this.duration *= count;
            return this.Ease(Easing.Repeat(count));
        }

        public Tween<T> PingPong()
        {
            this.duration *= 2;
            return this.Ease(Easing.PingPong);
        }


        public Coroutine Run(MonoBehaviour executor)
        {
            return executor.StartCoroutine(this);
        }
    }

    public class TweenKitUtil
    {
        public static double LerpDoubleUnclamped(double a, double b, float t)
        {
            return a + (b - a) * t;
        }
    }

    public static class TweenKit
    {
        public static Tween<float> Float(float from, float to, float duration, Action<float> apply)
        {
            return new Tween<float>(from, to, duration, Mathf.LerpUnclamped, apply);
        }

        public static Tween<float> Angle(float from, float to, float duration, Action<float> apply)
        {
            return new Tween<float>(from, to, duration, Mathf.LerpAngle, apply);
        }

        public static Tween<double> Double(double from, double to, float duration, Action<double> apply)
        {
            return new Tween<double>(from, to, duration, TweenKitUtil.LerpDoubleUnclamped, apply);
        }

        public static Tween<Vector2> Vector2(Vector2 from, Vector2 to, float duration, Action<Vector2> apply)
        {
            return new Tween<Vector2>(from, to, duration, UnityEngine.Vector2.LerpUnclamped, apply);
        }

        public static Tween<Vector3> Vector3(Vector3 from, Vector3 to, float duration, Action<Vector3> apply)
        {
            return new Tween<Vector3>(from, to, duration, UnityEngine.Vector3.LerpUnclamped, apply);
        }

        public static Tween<Vector4> Vector4(Vector4 from, Vector4 to, float duration, Action<Vector4> apply)
        {
            return new Tween<Vector4>(from, to, duration, UnityEngine.Vector4.LerpUnclamped, apply);
        }

        public static Tween<Color> Color(Color from, Color to, float duration, Action<Color> apply)
        {
            return new Tween<Color>(from, to, duration, UnityEngine.Color.LerpUnclamped, apply);
        }

        public static Tween<Quaternion> Quaternion(Quaternion from, Quaternion to, float duration, Action<Quaternion> apply)
        {
            return new Tween<Quaternion>(from, to, duration, UnityEngine.Quaternion.LerpUnclamped, apply);
        }
    }

    public static class Coroutines
    {
        public static IEnumerator Completion(IEnumerator operation, Action done)
        {
            yield return operation;
            done();
        }

        public static IEnumerator Series(params IEnumerator[] operations)
        {
            for (int i = 0; i < operations.Length; ++i)
            {
                yield return operations[i];
            }
        }

        public static IEnumerator Parallel(MonoBehaviour executor, params IEnumerator[] operations)
        {
            var coroutines = StartAll(executor, operations);
            while (coroutines.All((c) => c != null)) yield return null;
        }

        // TODO: we need some way to make these coroutines 'dependent' so canceling the race will cancel these as well.
        public static IEnumerator Race(MonoBehaviour executor, params IEnumerator[] operations)
        {
            var coroutines = StartAll(executor, operations);
            while (coroutines.Any((c) => c != null)) yield return null;
            StopAll(executor, coroutines);
        }

        public static Coroutine[] StartAll(MonoBehaviour executor, IEnumerator[] operations)
        {
            var coroutines = new Coroutine[operations.Length];
            for (int i = 0; i < operations.Length; ++i)
            {
                var j = i; // don't want to capture i
                coroutines[j] = executor.StartCoroutine(Completion(operations[j], () =>
                {
                    coroutines[j] = null;
                }));
            }
            return coroutines;
        }

        public static void StopAll(MonoBehaviour executor, Coroutine[] coroutines)
        {
            for (int i = 0; i < coroutines.Length; ++i)
            {
                if (coroutines[i] != null)
                {
                    executor.StopCoroutine(coroutines[i]);
                }
            }
        }
    }

    public static class TweenKitTranformExtensions
    {

        public static Tween<Vector3> TweenPosition(this Transform transform, Vector3 to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Vector3(transform.localPosition, to, duration, (v) => transform.localPosition = v) :
                TweenKit.Vector3(transform.position, to, duration, (v) => transform.position = v);
        }

        public static Tween<float> TweenX(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Float(transform.localPosition.x, to, duration, (v) =>
                {
                    var p = transform.localPosition;
                    p.x = v;
                    transform.localPosition = p;
                }) :
                TweenKit.Float(transform.position.x, to, duration, (v) =>
                {
                    var p = transform.position;
                    p.x = v;
                    transform.position = p;
                });
        }
        public static Tween<float> TweenY(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Float(transform.localPosition.y, to, duration, (v) =>
                {
                    var p = transform.localPosition;
                    p.y = v;
                    transform.localPosition = p;
                }) :
                TweenKit.Float(transform.position.y, to, duration, (v) =>
                {
                    var p = transform.position;
                    p.y = v;
                    transform.position = p;
                });
        }

        public static Tween<float> TweenZ(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Float(transform.localPosition.z, to, duration, (v) =>
                {
                    var p = transform.localPosition;
                    p.z = v;
                    transform.localPosition = p;
                }) :
                TweenKit.Float(transform.position.z, to, duration, (v) =>
                {
                    var p = transform.position;
                    p.z = v;
                    transform.position = p;
                });
        }

        public static Tween<Quaternion> TweenRotation(this Transform transform, Quaternion to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Quaternion(transform.localRotation, to, duration, (v) => transform.localRotation = v) :
                TweenKit.Quaternion(transform.rotation, to, duration, (v) => transform.rotation = v);
        }

        public static Tween<float> TweenPitch(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Angle(transform.localEulerAngles.x, to, duration, (v) =>
                {
                    var a = transform.localEulerAngles;
                    a.x = v;
                    transform.localEulerAngles = a;
                }) :
                TweenKit.Angle(transform.eulerAngles.x, to, duration, (v) =>
                {
                    var a = transform.eulerAngles;
                    a.x = v;
                    transform.eulerAngles = a;
                });
        }

        public static Tween<float> TweenYaw(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Angle(transform.localEulerAngles.y, to, duration, (v) =>
                {
                    var a = transform.localEulerAngles;
                    a.y = v;
                    transform.localEulerAngles = a;
                }) :
                TweenKit.Angle(transform.eulerAngles.y, to, duration, (v) =>
                {
                    var a = transform.eulerAngles;
                    a.y = v;
                    transform.eulerAngles = a;
                });
        }

        public static Tween<float> TweenRoll(this Transform transform, float to, float duration, bool local = false)
        {
            return local ?
                TweenKit.Angle(transform.localEulerAngles.z, to, duration, (v) =>
                {
                    var a = transform.localEulerAngles;
                    a.z = v;
                    transform.localEulerAngles = a;
                }) :
                TweenKit.Angle(transform.eulerAngles.z, to, duration, (v) =>
                {
                    var a = transform.eulerAngles;
                    a.z = v;
                    transform.eulerAngles = a;
                });
        }

        public static Tween<Vector3> TweenLocalScale(this Transform transform, Vector3 to, float duration)
        {
            return TweenKit.Vector3(transform.localScale, to, duration, (v) => { transform.localScale = v; });
        }
    }

    public static class TweenKitMaterialExtensions
    {
        public static Tween<Color> TweenColor(this Material material, Color to, float duration)
        {
            return TweenKit.Color(material.color, to, duration, (v) => material.color = v);
        }
    }
}

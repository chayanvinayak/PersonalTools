using System;
using System.Linq;
using UnityEngine;

namespace ITK
{
    public delegate T Filter<T>(T x, float dt);

    // See: https://en.wikipedia.org/wiki/Exponential_smoothing
    public static class Filters
    {
        public delegate T Param<T>(float dt);

        public static float GainFromCutoff(float cutoff, float dt) => dt / (1f / (2f * Mathf.PI * cutoff) + dt);

        public static Filter<T> Identity<T>() { return (x, dt) => x; }
        public static Filter<T> Cascade<T>(params Filter<T>[] filters) =>
            (x, dt) => filters.Aggregate(x, (x2, f) => f(x2, dt));
        public static Filter<T> Cascade<T>(Func<Filter<T>> filterFactor, int count) =>
            Cascade(Enumerable.Repeat(filterFactor, count).Select((factory) => factory()).ToArray());

        public static Filter<T> Velocity<T>(float dxFilterCutoff = 2f)
        {
            var zero = (T)FuncMath<T>.Zero;
            var difference = FuncMath<T>.Difference;
            var scale = FuncMath<T>.Scale;
            T s = FuncMath<T>.Zero; bool first = true;

            var dxfilterParams = ScriptableObject.CreateInstance<SingleExponentialParameters>();
            dxfilterParams.CutoffFrequency = dxFilterCutoff;
            var dxfilter = FilterParameters.CreateFilter<T>(dxfilterParams);
            //var dxfilter = FilterParameters.CreateFilter<T>(null);
            return (x, dt) =>
            {
                if (first) { first = false; s = x; return zero; }
                var velocity = scale(difference(x, s), (1f) / Mathf.Max(0.00001f, dt)); // unfiltered velocity
                s = x; // save for next time
                return dxfilter(velocity, dt); // return filtered velocity
            };
        }

        public static Filter<T> SingleExponentialCore<T>(Param<float> gain)
        {
            var lerp = FuncMath<T>.Lerp;
            T s = default; bool first = true;
            return (x, dt) =>
            {
                if (first) { first = false; return s = x; }
                return s = lerp(s, x, gain(dt));
            };
        }
        public static Filter<T> DoubleExponentialCore<T>(Param<(float gain, float vgain, float vfactor)> parameters)
        {
            var lerp = FuncMath<T>.Lerp;
            var sum = FuncMath<T>.Sum;
            var scale = FuncMath<T>.Scale;
            var difference = FuncMath<T>.Difference;
            T s = default, b = FuncMath<T>.Zero; bool first = true;
            return (x, dt) =>
            {
                if (first) { first = false; return s = x; }
                var (gain, vgain, vfactor) = parameters(dt);
                var ns = lerp(sum(s, b), x, gain);
                b = lerp(b, scale(difference(ns, s), vfactor), vgain);
                return s = ns;
            };
        }

        // This is a generalization of the OneEuro filter described here: https://hal.inria.fr/hal-00670496/document
        public static Filter<T> OneCurrency<T, TP, TVP>(Param<(float cutoff, float vcutoff, float relax)> parameters,
                                                      Action<TVP, float> applyVelocityCutoff,
                                                      Func<float, float, float, float, float> getCutoff,
                                                      Action<TP, float> applyCutoff)
            where TP : ScriptableObject, IFilterParameters
            where TVP : ScriptableObject, IFilterParameters
        {
            var difference = FuncMath<T>.Difference;
            var scale = FuncMath<T>.Scale;
            var magnitude = FuncMath<T>.Magnitude;
            var xfilterParams = ScriptableObject.CreateInstance<TP>();
            var xfilter = FilterParameters.CreateFilter<T>(xfilterParams);
            var dxfilterParams = ScriptableObject.CreateInstance<TVP>();
            var dxfilter = FilterParameters.CreateFilter<T>(dxfilterParams);
            T s = FuncMath<T>.Zero; bool first = true;
            return (x, dt) =>
            {
                if (first) { first = false; s = xfilter(x, dt); }
                var (baseCutoff, vcutoff, relax) = parameters(dt);
                applyVelocityCutoff(dxfilterParams, vcutoff);
                var velocity = scale(difference(x, s), 1f / Mathf.Max(0.00001f, dt)); // unfiltered velocity
                var filteredSpeed = magnitude(dxfilter(velocity, dt)); // filtered speed
                applyCutoff(xfilterParams, getCutoff(baseCutoff, relax, filteredSpeed, dt));
                s = xfilter(x, dt);
                return s;
            };
        }

        public static Filter<T> SingleExponential<T>(SingleExponentialParameters parameters) =>
            SingleExponentialCore<T>((dt) => GainFromCutoff(parameters.CutoffFrequency, dt));

        public static Filter<T> DoubleExponential<T>(SimpleDoubleExponentialParameters parameters) =>
            DoubleExponentialCore<T>((dt) => (parameters.CutoffFrequency, parameters.CutoffFrequency, 1.0f));
        public static Filter<T> DoubleExponential<T>(DoubleExponentialParameters parameters) =>
            DoubleExponentialCore<T>((dt) => (GainFromCutoff(parameters.CutoffFrequency, dt), GainFromCutoff(parameters.VelocityCutoffFrequency, dt), parameters.VelocityFactor));

        public static Filter<T> OneEuro<T>(OneEuroParameters parameters) =>
            OneCurrency<T, SingleExponentialParameters, SingleExponentialParameters>(
                (dt) => (parameters.CutoffFrequency, parameters.VelocityCutoffFrequency, parameters.SpeedRelaxStrength),
                (fparams, cutoff) => fparams.CutoffFrequency = cutoff,
                (baseCutoff, relax, speed, dt) => baseCutoff + relax * speed,
                (fparams, cutoff) => fparams.CutoffFrequency = cutoff);
        public static Filter<T> OneRupee<T>(OneRupeeParameters parameters)
        {
            var cutoffFilterParams = ScriptableObject.CreateInstance<SingleExponentialParameters>();
            var cutoffFilter = FilterParameters.CreateFilter<float>(cutoffFilterParams);
            return OneCurrency<T, SingleExponentialParameters, SingleExponentialParameters>(
                (dt) => (1 /*ignored*/, parameters.VelocityCutoffFrequency, 1 /*ignored*/),
                (fparams, cutoff) => fparams.CutoffFrequency = cutoff,
                (baseCutoff, relax, speed, dt) =>
                {
                    cutoffFilterParams.CutoffFrequency = parameters.CutoffCutoffFrequency;
                    var effectiveCutoff = parameters.SpeedToCutoffFrequency.Evaluate(speed);
                    var filteredCutoff = cutoffFilter(effectiveCutoff, dt);
                    return filteredCutoff;
                },
                (fparams, cutoff) => fparams.CutoffFrequency = cutoff);
        }
    }
}

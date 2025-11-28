using System;
using UnityEngine;

namespace ITK
{
    public class SmoothLatch<T> where T : struct
    {
        public T CurrentValue;
        public bool Holding = false;
        public T HeldValue = default;
        float targetLerp = 1f;
        float currentLerp = 1f;
        FuncMath.Lerp<T> lerp = FuncMath<T>.Lerp;

        public SmoothLatch(FuncMath.Lerp<T> lerp = null)
        {
            this.lerp = lerp == null ? FuncMath<T>.Lerp : lerp;
        }

        public T Update(T desiredValue, bool hold, float transitionSpeed = 0.01f)
        {
            if (hold && !Holding) // begin holding
            {
                Holding = true;
                HeldValue = CurrentValue;
                targetLerp = 0f;
                currentLerp = 0f;
            }
            else if (!hold && Holding) // release hold
            {
                Holding = false;
                targetLerp = 1f;
                currentLerp = 0f;
            }

            currentLerp = Mathf.Lerp(currentLerp, targetLerp, transitionSpeed);
            return CurrentValue = lerp(HeldValue, desiredValue, currentLerp);
        }
    }
}

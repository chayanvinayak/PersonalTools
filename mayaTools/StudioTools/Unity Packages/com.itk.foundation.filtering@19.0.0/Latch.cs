using System;
using UnityEngine;

namespace ITK
{
    public class Latch<T> where T : struct
    {
        public T CurrentValue { get; private set; }
        public bool Holding { get; private set; } = false;
        T HeldValue = default;

        public Latch(T initialValue = default(T))
        {
            CurrentValue = initialValue;
        }
        
        public T Update(T desiredValue, bool hold)
        {
            if (hold && !Holding) // begin holding
            {
                HeldValue = CurrentValue; // hold the previous value
            }

            Holding = hold;

            return CurrentValue = Holding ? HeldValue : desiredValue;
        }
    }
}

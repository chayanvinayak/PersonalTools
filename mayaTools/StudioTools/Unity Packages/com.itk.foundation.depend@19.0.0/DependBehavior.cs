using UnityEngine;

namespace ITK
{
    // base class for Depend-aware MonoBehaviors
    public class DependBehavior : MonoBehaviour
    {
        protected virtual void Awake()
        {
            Depend.InjectAwake(this);
        }

        protected virtual void Start()
        {
            Depend.InjectStart(this);
        }
    }

    public class SafeEnableBehavior : DependBehavior
    {
        public bool Started { get; private set; } = false;

        protected override void Start()
        {
            base.Start();
            Started = true;
            SafeEnable();
        }

        void OnEnable()
        {
            if (Started)
                SafeEnable();
        }

        void OnDisable()
        {
            SafeDisable();
        }

        protected virtual void SafeEnable()
        {

        }
        protected virtual void SafeDisable()
        {

        }
    }
}

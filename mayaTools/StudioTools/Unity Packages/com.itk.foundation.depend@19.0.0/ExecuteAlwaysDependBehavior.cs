using UnityEditor;
using UnityEngine;

namespace ITK
{
    [ExecuteAlways]
    public class ExecuteAlwaysDependBehavior : SafeEnableBehavior
#if UNITY_EDITOR
        , ISerializationCallbackReceiver, IHaveEditModeDependHelper
#endif
    {
        protected override void Awake()
        {
#if UNITY_EDITOR
            // care has to be taken due to ExecuteAlways
            lock (DependHelper)
            {
                DependHelper.InjectAwake(this);
#else
            {
                base.Awake();
#endif
                AwakeCore();
            }
        }

        protected virtual void AwakeCore()
        {
        }

        protected override void Start()
        {
#if UNITY_EDITOR
            // care has to be taken due to ExecuteAlways
            lock (DependHelper)
            {
#else
            {
#endif
                base.Start();
                StartCore();
            }
        }
        protected virtual void StartCore()
        {
        }
        protected void OnDestroy()
        {
#if UNITY_EDITOR
            // care has to be taken due to ExecuteAlways
            lock (DependHelper)
            {
                DependHelper.OnDestroy(this);
#else
            {
#endif
                OnDestroyCore();
            }
        }

        protected virtual void OnDestroyCore()
        {
        }

        protected virtual void OnEnable()
        {
#if UNITY_EDITOR
            AssemblyReloadEvents.beforeAssemblyReload += OnBeforeAssemblyReload;
            AssemblyReloadEvents.afterAssemblyReload += OnAfterAssemblyReload;
#endif
        }

        protected virtual void OnDisable()
        {
#if UNITY_EDITOR
            AssemblyReloadEvents.beforeAssemblyReload -= OnBeforeAssemblyReload;
            AssemblyReloadEvents.afterAssemblyReload -= OnAfterAssemblyReload;
#endif
        }


#if UNITY_EDITOR
        [SerializeField, HideInInspector] EditModeDependHelper dependHelper = new EditModeDependHelper();
        public EditModeDependHelper DependHelper => dependHelper;

        public void OnAfterDeserialize()
        {
            lock (DependHelper)
            {
                DependHelper.OnAfterDeserialize(this);
            }
        }

        public void OnBeforeSerialize()
        {
            lock (DependHelper)
            {
                DependHelper.OnBeforeSerialize(this);
            }
        }

        public void OnBeforeAssemblyReload()
        {
            lock (DependHelper)
            {
                DependHelper.OnBeforeAssemblyReload(this);
            }
        }

        public void OnAfterAssemblyReload()
        {
            lock (DependHelper)
            {
                DependHelper.OnAfterAssemblyReload(this);
            }
        }
#endif
    }
}

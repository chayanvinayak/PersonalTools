using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITK
{
    public enum ClipPhase
    {
        Input,
        Render
    }

    [InspectorHelp("Supports participating in the clipping process.",
               "A clip provider typically maintains a set of clip planes that can be used to clip visuals, input, etc.")]
    public interface IClipProvider
    {
        void OnUpdateClip(int generation, ClipPhase phase);
    }

    [AddComponentMenu("ITK/Core/ClipManager")]
    [InspectorHelp("Manages all clip providers and updates them before input and rendering.",
                   "Clip providers should register and unregister with ClipManager when they're active in the heirarchy.")]
    public class ClipManager : ExecuteAlwaysDependBehavior, ISupportDependCaching
    {
        [Depend] public InputRouter InputRouter;
        int generation;
        List<IClipProvider> providers;

        protected override void AwakeCore()
        {
            generation = 0;
            providers = new List<IClipProvider>();
        }

        protected override void OnDestroyCore()
        {
            providers = null;
        }

        public void RegisterProvider(IClipProvider provider)
        {
            if (providers != null)
                providers.Add(provider);
        }

        public void UnregisterProvider(IClipProvider provider)
        {
            if (providers != null)
                providers.Remove(provider);
        }

        protected void UpdateClipsFromLayout()
        {
            UpdateClips(ClipPhase.Input);
        }

        protected void LateUpdate()
        {
            UpdateClips(ClipPhase.Render);
        }

        public void UpdateClips(ClipPhase phase)
        {
            if (providers == null)
            {
#if UNITY_EDITOR
                // This can happen because the assembly is reloaded and Start isn't run again.
                // we can manualy disover all providers.
                providers = FindObjectsOfType<MonoBehaviour>().OfType<IClipProvider>().ToList();
#else
                throw new Exception($"{nameof(providers)} should be initialized prior to Update");
#endif
            }
            var count = providers.Count;
            generation++;
            for (int i = 0; i < count; ++i)
            {
                var po = providers[i] as UnityEngine.Object;
                if (!po)
                {
                    // remove dead providers
                    providers.RemoveAt(i--);
                    count--;
                }
                else
                {
                    providers[i].OnUpdateClip(generation, phase);
                }
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(ClipManager))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ClipManager> { }
#endif
    }
}

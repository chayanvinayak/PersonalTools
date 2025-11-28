using UnityEditor;
using UnityEngine;

namespace ITK
{
    public class DependController : MonoBehaviour
    {
        public bool EnableDebugLogging = false;
        public bool OnlyLogExpensiveSearches = true;

        // ensure a clean state at the scene load
        void Awake()
        {
            Depend.EnableDebugLogging = EnableDebugLogging;
            Depend.OnlyLogExpensiveSearches = OnlyLogExpensiveSearches;
            Depend.ClearCache();
            Depend.ClearCounters();
        }
#if UNITY_EDITOR
        [CustomEditor(typeof(DependController))]
        [CanEditMultipleObjects]
        public class Editor : UnityEditor.Editor
        {
            public override void OnInspectorGUI()
            {
                base.OnInspectorGUI();

                Depend.EnableDebugLogging = (target as DependController).EnableDebugLogging;
                Depend.OnlyLogExpensiveSearches = (target as DependController).OnlyLogExpensiveSearches;

                if (GUILayout.Button("Clear Cache"))
                {
                    Depend.ClearCache();
                }

                if (GUILayout.Button("Clear Counters"))
                {
                    Depend.ClearCounters();
                }

                if (GUILayout.Button("Log Counters"))
                {
                    Depend.LogCounters();
                }
            }
        }
#endif
    }
}

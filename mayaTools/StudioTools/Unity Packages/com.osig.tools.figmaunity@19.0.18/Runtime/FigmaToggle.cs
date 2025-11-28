using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using System.Linq;

#if OCUI
using ProtoKitUI;
using SM = OSIG.Tools.StateMachines;
#endif

#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.EditorTools;
#endif


namespace FigmaUnity
{

#if OCUI
    public class FigmaToggle : FigmaInteractiveElement
    {
        public FigmaToggleGroup FigmaToggleGroupComp = null;
        

        protected override void OnEnable()
        {
            base.OnEnable();
            if (StateMachineComp != null && StateMachineComp.Machine.IsCreated)
            {
                base.IsActive = StateMachineComp.Machine?.CurrentState == FigmaOCUICore.ON_STATE_NAME;
            }

            if (FigmaToggleGroupComp == null)
            {
                FigmaToggleGroupComp = FigmaOCUICore.FindComponentOnClosestAncestor<FigmaToggleGroup> (transform);
            }
            if (FigmaToggleGroupComp != null &&
                FigmaToggleGroupComp.FigmaToggles != null &&
                !FigmaToggleGroupComp.FigmaToggles.Contains(this))
            {
                FigmaToggleGroupComp.FigmaToggles.Add(this);
            }
        }
        public void OnDisable()
        {
            if (FigmaToggleGroupComp != null && 
                FigmaToggleGroupComp.FigmaToggles != null &&
                FigmaToggleGroupComp.FigmaToggles.Contains(this))
            {
                FigmaToggleGroupComp.FigmaToggles.Remove(this);
            }
        }

        public void TransitionToAlternateState()
        {
            string stateName = null;
            if (base.IsActive)
            {
                stateName = FigmaOCUICore.OFF_STATE_NAME;
            }
            else
            {
                stateName = FigmaOCUICore.ON_STATE_NAME;
                FigmaToggleGroupComp?.SwitchOtherTogglesToOffState(this);
            }
            TransitionToState(stateName);
            for (int i = 0, count = OnStateTransition.Count; i < count; i++)
            {
                OnStateTransition[i].Invoke();
            }
        }
        public override void TransitionToState(string stateName)
        {
            if (StateMachineComp == null)
            {
                Debug.LogWarning("StateMachine is not defined for " + transform.name);
                return;
            }

            IsActive = stateName == FigmaOCUICore.ON_STATE_NAME;
            StateMachineComp.Machine.TransitionToState(stateName);

            for (int i = 0, count = OnStateTransition.Count; i < count; i++)
            {
                OnStateTransition[i].Invoke();
            }
        }
    }

#if UNITY_EDITOR
    [CanEditMultipleObjects]
    //[CustomEditor(typeof(FigmaInteractiveElement))]
    [CustomEditor(typeof(FigmaButton), editorForChildClasses: true)]
    public class FigmaToggleEditor : FigmaInteractiveElementEditor
    {
        private SerializedProperty _figmaToggleGroup;

        protected override void OnEnable()
        {
            base.OnEnable();
            _figmaToggleGroup = serializedObject.FindProperty(nameof(FigmaToggle.FigmaToggleGroupComp));
            HideProperties();

        }

        protected override void HideProperties()
        {
            base.HideProperties();
            Hide(nameof(FigmaToggle.FigmaToggleGroupComp));
        }

        protected override void DrawUI()
        {
            base.DrawUI();
            EditorGUILayout.PropertyField(_figmaToggleGroup);
        }
    }
#endif

#endif
}
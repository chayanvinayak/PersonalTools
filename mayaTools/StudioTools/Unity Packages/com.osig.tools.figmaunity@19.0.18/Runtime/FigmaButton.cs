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
    public class FigmaButton : FigmaInteractiveElement
    {
        public FigmaButtonGroup FigmaButtonGroupComp = null;

        protected override void OnEnable()
        {
            base.OnEnable();
            if (StateMachineComp != null && StateMachineComp.Machine.IsCreated)
            {
                base.IsActive = StateMachineComp.Machine?.CurrentState == FigmaOCUICore.ACTIVE_STATE_NAME;
            }

            if (FigmaButtonGroupComp == null)
            {
                FigmaButtonGroupComp = FigmaOCUICore.FindComponentOnClosestAncestor<FigmaButtonGroup>(transform);
            }
            if (FigmaButtonGroupComp != null &&
                FigmaButtonGroupComp.FigmaButtons != null &&
                !FigmaButtonGroupComp.FigmaButtons.Contains(this))
            {
                FigmaButtonGroupComp.FigmaButtons.Add(this);
            }
        }
        public void OnDisable()
        {
            if (FigmaButtonGroupComp != null &&
                FigmaButtonGroupComp.FigmaButtons != null &&
                FigmaButtonGroupComp.FigmaButtons.Contains(this))
            {
                FigmaButtonGroupComp.FigmaButtons.Remove(this);
            }
        }


        public override void TransitionToState(string stateName)
        {
            string finalStateName = stateName;
            if (StateMachineComp == null)
            {
                Debug.LogWarning("StateMachine is not defined for " + transform.name);
                return;
            }
            if (stateName == FigmaOCUICore.NORMAL_STATE_NAME)
            {
                // If button is currently at active state and cursors hovers out and come back over then instead of Normal state 
                // button should go to Active state

                if (IsActive)
                {
                    finalStateName = FigmaOCUICore.ACTIVE_STATE_NAME;
                }
                else
                {
                    finalStateName = FigmaOCUICore.NORMAL_STATE_NAME;
                }
            }
            else if (stateName == FigmaOCUICore.ACTIVE_STATE_NAME)
            {
                // Active state is a special case where state machine switches to Normal state if Active state is not found
                // In the default settings "Click" event transitions SM to "active" state and following condition will handle
                // the transition whether or not the "active" exists.

                bool stateFound = StateMachineComp.Machine.TryFindStateRef(FigmaOCUICore.ACTIVE_STATE_NAME, out _stateRef);
                if (stateFound)
                {
                    finalStateName = FigmaOCUICore.ACTIVE_STATE_NAME;
                    base.IsActive = true;
                    FigmaButtonGroupComp?.SwitchOtherButtonsToNormalState(this);
                }
                else
                {
                    finalStateName = FigmaOCUICore.NORMAL_STATE_NAME;
                    base.IsActive = false;
                }
            }

            StateMachineComp.Machine.TransitionToState(finalStateName);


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
    public class FigmaButtonEditor : FigmaInteractiveElementEditor
    {
        private SerializedProperty _figmaButtonGroup;

        protected override void OnEnable()
        {
            base.OnEnable();
            _figmaButtonGroup = serializedObject.FindProperty(nameof(FigmaButton.FigmaButtonGroupComp));
            HideProperties();

        }

        protected void HideProperties()
        {
            base.HideProperties();
            Hide(nameof(FigmaButton.FigmaButtonGroupComp));
        }

        protected override void DrawUI()
        {
            base.DrawUI();
            EditorGUILayout.PropertyField(_figmaButtonGroup);
        }
    }
#endif

#endif
}
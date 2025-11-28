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
using OSIG.Tools.Utility;
#endif


namespace FigmaUnity
{

#if OCUI
    public class FigmaInteractiveElement : ProtokitUIButton
    {
        [SerializeField]
        public SM.StateMachineBehaviour StateMachineComp;

        public string InteractiveGroupName = string.Empty;
        
        public List<UnityEvent> OnStateTransition = new List<UnityEvent>();

        public SM.StateRef _stateRef = new SM.StateRef();

        public bool IsActive = false;
/*      {
            get;
            protected set;
        } = false;*/

        protected override void OnEnable()
        {
            base.OnEnable();

        }

        public virtual void ForceTransitionToState(string stateName)
        {
            StateMachineComp.Machine.TransitionToState(stateName);
        }

        public virtual void TransitionToState(string stateName)
        {

        }

        public void SetActive(bool status)
        {
            IsActive = status;
        }

    }
#if UNITY_EDITOR
    [CanEditMultipleObjects]
    //[CustomEditor(typeof(FigmaInteractiveElement))]
    [CustomEditor(typeof(FigmaInteractiveElement), editorForChildClasses: true)]
    public class FigmaInteractiveElementEditor : EditorBase
    {
        private SerializedProperty _whenCancel;
        private SerializedProperty _whileHovering;
        private SerializedProperty _whilePressing;
        private SerializedProperty _layoutComponentBase;
        private SerializedProperty _element;
        private SerializedProperty _elementManipulatorModel;
        private SerializedProperty _elementManipulatorController;
        private SerializedProperty _touchSettings;

        private SerializedProperty _onStateTransition;
        private SerializedProperty _stateMachine;
        private SerializedProperty _isActive;
        private SerializedProperty _interactiveGroupName;

        bool showInfo = false;

        protected override void OnEnable()
        {
            base.OnEnable();
            _whenCancel = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.WhenCancel));
            _whileHovering = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.WhileHovering));
            _whilePressing = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.WhilePressing));
            _layoutComponentBase = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.LayoutComponentBase));
            _element = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.Element));
            _elementManipulatorModel = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.ElementManipulationModel));
            _elementManipulatorController = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.ElementManipulationController));
            _touchSettings = serializedObject.FindProperty(nameof(ProtokitUIButton.TouchSettings));

            _stateMachine = serializedObject.FindProperty(nameof(FigmaInteractiveElement.StateMachineComp));
            _isActive = serializedObject.FindProperty(nameof(FigmaInteractiveElement.IsActive));
            _onStateTransition = serializedObject.FindProperty(nameof(FigmaInteractiveElement.OnStateTransition));
            _interactiveGroupName = serializedObject.FindProperty(nameof(FigmaInteractiveElement.InteractiveGroupName));

            HideProperties();
            Defer(DrawUI);
        }
        protected virtual void HideProperties()
        {
            Hide("proximityEnter", "proximityExit");
            Hide("proximityCollider", "proximityHysteresisCollider");
            Hide("hoverCollider", "hoverHysteresisCollider");
            Hide("hitCollider", "hitHysteresisCollider");
            Hide(nameof(ProtokitUIButton.DrawDebug));
            Hide(nameof(ProtokitUIButton.TouchSettings));

            Hide(nameof(ProtokitUIBehaviour.WhenCancel));
            Hide(nameof(ProtokitUIBehaviour.WhileHovering));
            Hide(nameof(ProtokitUIBehaviour.WhilePressing));
            Hide(nameof(ProtokitUIBehaviour.LayoutComponentBase));
            Hide(nameof(ProtokitUIBehaviour.Element));
            Hide(nameof(ProtokitUIBehaviour.ElementManipulationModel));
            Hide(nameof(ProtokitUIBehaviour.ElementManipulationController));

            Hide(nameof(FigmaInteractiveElement.OnStateTransition));
            Hide(nameof(FigmaInteractiveElement.StateMachineComp));
            Hide(nameof(FigmaInteractiveElement.IsActive));
            Hide(nameof(FigmaInteractiveElement.InteractiveGroupName));
                
        }

        protected virtual void DrawUI()
        {
            showInfo = EditorGUILayout.BeginFoldoutHeaderGroup(showInfo, "Additional Settings");
            if (showInfo)
            {
                EditorGUILayout.PropertyField(_isActive);
                EditorGUILayout.PropertyField(_interactiveGroupName);
                EditorGUILayout.PropertyField(_stateMachine);
                EditorGUILayout.PropertyField(_whenCancel);
                EditorGUILayout.PropertyField(_whileHovering);
                EditorGUILayout.PropertyField(_whilePressing);
                EditorGUILayout.PropertyField(_touchSettings);
                EditorGUILayout.PropertyField(_layoutComponentBase);
                EditorGUILayout.PropertyField(_element);
                EditorGUILayout.PropertyField(_elementManipulatorModel);
                EditorGUILayout.PropertyField(_elementManipulatorController);
            }
            EditorGUILayout.EndFoldoutHeaderGroup();
            EditorGUILayout.PropertyField(_onStateTransition);
        }
    }
#endif

#endif
}
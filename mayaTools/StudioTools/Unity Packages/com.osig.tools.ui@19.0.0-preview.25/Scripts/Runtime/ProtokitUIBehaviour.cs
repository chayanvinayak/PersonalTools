using System;
using System.Collections.Generic;
using System.Linq;
using ITK;
using JetBrains.Annotations;
using OSIG.Tools.Layout;
using OSIG.Tools.Units;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.EventSystems;

namespace ProtoKitUI {
    [ExecuteInEditMode]
    public class ProtokitUIBehaviour : MonoBehaviour, IPressStrengthHandler, IPressHandler, IHoverHandler, IClickHandler, ICancelHandler, IProvideUIElementSize{

        [Group("Dependencies")] public OCLayoutComponentBase LayoutComponentBase;
        [Group("Dependencies")] public Element Element;
        [Group("Dependencies")] public ElementManipulationModel ElementManipulationModel;
        [Group("Dependencies")] public ElementManipulationController ElementManipulationController;

        [Group("Direct Touch")]
        public TouchSettings TouchSettings;
        [Group("Direct Touch")]
        public bool DrawDebug;

        [Group("Interaction Events")] public ManipulationEvent WhenClick;
        [Group("Interaction Events")] public ManipulationEvent WhenHoverEnter;
        [Group("Interaction Events")] public ManipulationEvent WhenHoverExit;
        [Group("Interaction Events")] public ManipulationEvent WhileHovering; //Todo : Implementation
        [Group("Interaction Events")] public ManipulationEvent WhenPressDown;
        [Group("Interaction Events")] public ManipulationEvent WhenPressUp;
        [Group("Interaction Events")] public UnityEvent<float> WhilePressing;
        [Group("Interaction Events")] public UnityEvent WhenCancel;

        #region PROPERTIES

        [CanBeNull] public OCUnitsContext.Native UnitsContext => LayoutComponentBase != null ? LayoutComponentBase.UnitsContext : null;

        //Direct Touch
        private float _pressNormalizedAmount;

        public float PressNormalizedAmount {
            get{
                return _pressNormalizedAmount;
            }
            set {
                _pressNormalizedAmount = value;
            }
        }

        private float _pressDepth;
        public float PressDepth{
            get{
                return Mathf.Lerp(((IProvideUIElementSize)this).ContactDepth,((IProvideUIElementSize)this).CompressionDepth , PressNormalizedAmount);
            }
        }


        #endregion

        #region Initialize

        protected virtual void OnEnable() {
            EnsureValidReferences();
        }

        protected virtual void OnDisable() {

        }

        protected virtual void OnValidate()
        {
            ForceUpdateProperties();
        }


        #endregion

        #region Implementation

        public void OnClick(ManipulationEventArgs eventArgs) {
            WhenClick.Invoke(eventArgs);
        }

        public virtual void OnPressStrengthChanged(ManipulationChangedEventArgs<float> eventArgs) {
            if (eventArgs.Manipulator.Tags != ManipulatorTags.Poke) {
                WhilePressing?.Invoke(eventArgs.NewValue); // according to
            }
            PressNormalizedAmount = eventArgs.NewValue;

        }

        public virtual void OnPressChanged(ManipulationChangedEventArgs<bool> eventArgs) {
        }

        public virtual void OnHoverEnter(ManipulationEventArgs eventArgs) {
            WhenHoverEnter.Invoke(eventArgs);

        }

        public virtual void OnHoverExit(ManipulationEventArgs eventArgs) {
            WhenHoverExit?.Invoke(eventArgs);
        }

        public void OnCancel(BaseEventData eventData) {
            WhenCancel?.Invoke();
        }

        protected virtual void ForceUpdateProperties()
        {
            if (Element && TouchSettings && Element as BoxElement) {
                var boxElement = Element as BoxElement;
                boxElement.HitInflation.Front = TouchSettings.ContactDepth;

            }

            if (ElementManipulationController) {
                ElementManipulationController.ElementSize = this;
            }
        }

        protected virtual void EnsureValidReferences() {
            if (TryGetComponent(out OCLayoutComponentBase layoutComponentBase)) {
                LayoutComponentBase = layoutComponentBase;
            }
            if (TryGetComponent(out Element element)) {
                Element = element;
            }
            if (TryGetComponent(out ElementManipulationModel elementManipulationModel)) {
                ElementManipulationModel = elementManipulationModel;
            }
            if (TryGetComponent(out ElementManipulationController elementManipulationController)) {
                ElementManipulationController = elementManipulationController;
            }
        }

        Vector2 IProvideUIElementSize.BaseSize => (transform as RectTransform).sizeDelta;

        float IProvideUIElementSize.ContactDepth => TouchSettings != null ? TouchSettings.ContactDepth.GetMeters(UnitsContext) / transform.lossyScale.z : 0;

        float IProvideUIElementSize.ActivationDepth => TouchSettings != null ? -TouchSettings.TouchDownDepth.GetMeters(UnitsContext) / transform.lossyScale.z : 0; // convert from world to local depths

        float IProvideUIElementSize.DeactivationDepth => TouchSettings != null ? -TouchSettings.TouchUpDepth.GetMeters(UnitsContext) / transform.lossyScale.z : 0; // convert from world to local depths

        float IProvideUIElementSize.CompressionDepth => TouchSettings != null ? -TouchSettings.TouchLimiterDepth.GetMeters(UnitsContext) / transform.lossyScale.z : 0; // convert from world to local depths

        float IProvideUIElementSize.CurrentDepth => -PressDepth / transform.lossyScale.z; // convert from world to local depths



        #endregion

    }
}

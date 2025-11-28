using System;
using UnityEngine;
using UnityEditor;

namespace ITK
{
    [InspectorHelp("An event interface for handling got/lost focus events.",
                   "When the focus manager changes focus, it raises these events on the old/new focus element.")]
    public interface IFocusHandler
    {
        void OnLostFocus(FocusLostEventArgs args);
        void OnGotFocus(FocusChangedEventArgs args);
    }

    public class FocusChangedEventArgs : ITKEventArgs
    {
        public FocusChangedEventArgs(Element newFocusElement, Element oldFocusElement)
            : base(newFocusElement)
        {
            OldFocusElement = oldFocusElement;
        }

        public Element FocusElement => Target;
        public Element OldFocusElement { get; private set; }
    }

    public class FocusLostEventArgs : ITKEventArgs
    {
        public FocusLostEventArgs(Element lostFocusElement, Element newFocusElement)
            : base(lostFocusElement)
        {
            NewFocusElement = newFocusElement;
        }

        public Element FocusElement => Target;
        public Element NewFocusElement { get; private set; }
    }

    [AddComponentMenu("ITK/Core/FocusManager")]
    [InspectorHelp("Manages which ITK Element has focus.",
                   "FocusMananger support multiple focus scopes so that focus can be maintained between different 'windows'.\n\n" +
                   "A single element has focus at any point in time. When the changes IFocusChangeHandler events are reaised.\n\n" +
                   "The most common use it to have keyboard events go to the focused element, but other systems can utilized focus as well.")]
    public class FocusManager : DependBehavior, ISupportDependCaching
    {
        [Depend(Flags = DependFlags.Sibling | DependFlags.Create)] public FocusScope GlobalScope;
        [Depend] public InputRouter InputRouter;

        [Group(InspectorGroups.Events)]
        public UnityEventOfElement FocusChanged;

        [InspectorProperty]
        public FocusScope ActiveScope { get; private set; }

        [InspectorProperty]
        public Element FocusElement {  get { return ActiveScope?.FocusElement; } }

        Element setFocusAfterStart;

        protected override void Start()
        {
            base.Start();
            ActiveScope = GlobalScope;
            if (setFocusAfterStart)
            {
                SetFocus(setFocusAfterStart);
                setFocusAfterStart = null;
            }
        }

        public void RestoreFocus(GameObject go)
        {
            if (ActiveScope)
            {
                var oldScope = ActiveScope;
                ActiveScope = GetScope(go);
                if (oldScope != ActiveScope)
                    ChangeFocus(oldScope.FocusElement, ActiveScope.FocusElement);
            }
        }

        public void SetFocus(Element element)
        {
            if (ActiveScope)
            {
                var oldScopeFocus = ActiveScope.FocusElement;
                ActiveScope = GetScope(element.gameObject);
                ActiveScope.FocusElement = element;
                if (oldScopeFocus != element)
                    ChangeFocus(oldScopeFocus, element);
            }
            else
            {
                setFocusAfterStart = element;
            }
        }

        public void ClearFocus(GameObject go = null)
        {
            if (ActiveScope)
            {
                if (go == null && FocusElement != null) go = FocusElement.gameObject;

                var oldScopeFocus = ActiveScope.FocusElement;
                ActiveScope = GetScope(go);
                ActiveScope.FocusElement = null;
                if (oldScopeFocus != null)
                    ChangeFocus(oldScopeFocus, null);
            }
        }

        public FocusScope GetScope(GameObject go)
        {
            var scope = go.GetComponentInParent<FocusScope>();
            if (scope == null) scope = GlobalScope;
            return scope;
        }

        void ChangeFocus(Element oldFocus, Element newFocus)
        {
            if (oldFocus == newFocus) throw new Exception("Focus didn't change!");
            var changedEventArgs = new FocusChangedEventArgs(newFocus, oldFocus);
            if (FocusChanged != null) FocusChanged.Invoke(newFocus);
            if (oldFocus != null) { InputRouter.BubbleEvent<IFocusHandler, FocusLostEventArgs>(new FocusLostEventArgs(oldFocus, newFocus), (target, args) => target.OnLostFocus(args)); }
            if (newFocus != null) { InputRouter.BubbleEvent<IFocusHandler, FocusChangedEventArgs>(changedEventArgs, (target, args) => target.OnGotFocus(args)); }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(FocusManager))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<FocusManager> {}
#endif
    }
}

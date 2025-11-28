using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    [AddComponentMenu("ITK/Core/InputRouter")]
    [InspectorHelp("Handles eventing & event bubbling",
                   "InputRouter routes events to these targets, and bubbles the events until it finds a handler.")]
    public class InputRouter : DependBehavior, ISupportDependCaching
    {
        List<Element> tempBubbleRoute = new List<Element>();
        public Element[] GetBubbleRoute(Element element)
        {
            // It's not clear if GetComponentsInParent garentees any ordering, so we'll walk up ourselves.
            tempBubbleRoute.Clear(); // reuse the object to reduce allocations
            while (element != null)
            {
                tempBubbleRoute.Add(element);
                var parent = element.transform.parent;
                if (parent == null) break;
                element = parent.GetComponentInParent<Element>(); // this gets the Element on this element OR it's up tree
            }
            return tempBubbleRoute.ToArray();
        }

        public void BubbleEvent<T, E>(E eventArgs, Action<T, E> callback) where E : ITKEventArgs
        {
            RouteEvent(GetBubbleRoute(eventArgs.Target), eventArgs, callback);
        }

        public void RouteEvent<T, E>(Element[] route, E eventArgs, Action<T, E> callback) where E : ITKEventArgs
        {
            if (route == null) return;
            foreach (var element in route)
            {
                if (element.gameObject.activeInHierarchy)
                {
                    foreach (var handler in element.GetComponents<T>())
                    {
                        var component = handler as MonoBehaviour;
                        if (component != null && component.enabled)
                        {
                            try
                            {
                                callback(handler, eventArgs);
                            }
                            catch (Exception e)
                            {
                                Debug.LogError($"Unhandled exception from {nameof(InputRouter)} event handler on {element.gameObject.name}\n{e}");
                            }

                            if (eventArgs.HandlePolicy >= EventHandlePolicy.StopPropogation) return;
                        }
                    }
                }

                if (eventArgs.HandlePolicy >= EventHandlePolicy.StopBubbling) return;
            }
        }


#if UNITY_EDITOR
        [CustomEditor(typeof(InputRouter))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<InputRouter> { }
#endif
    }
}

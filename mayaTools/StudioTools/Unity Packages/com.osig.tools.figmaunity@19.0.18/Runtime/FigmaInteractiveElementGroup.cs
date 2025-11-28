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
    public class FigmaInteractiveElementGroup : MonoBehaviour
    {
        [System.Serializable]
        public class GroupNameAndElements<T>
        {
            public string ElementGroupName;
            public List<T> Elements;

            public GroupNameAndElements(string groupName)
            {
                ElementGroupName = groupName;
            }
            public GroupNameAndElements(string groupName, List<T> elements)
            {
                ElementGroupName = groupName;
                Elements = elements;
            }
        }
    }
#endif
}
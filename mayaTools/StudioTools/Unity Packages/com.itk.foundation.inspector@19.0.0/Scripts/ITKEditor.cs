using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEngine;

namespace ITK
{
#if UNITY_EDITOR
    /// <summary>
    /// The ITKEditor provides common functionality for improving the inspector experience.
    /// This includes:
    ///     Grouping
    ///     Auto-grouping Depend properties
    ///     Component Tooltips
    /// </summary>
    /// <typeparam name="T"></typeparam>
    public class ITKEditor<T> : Editor where T : UnityEngine.Object
    {
        GUIStyle helpTip;

        struct PropInfo
        {
            public string PropertyPath;
            public string Group;
            public string Tooltip;
            public bool FromSerializedProperty;
            public MemberInfo MemberInfo;
            public EditorPlayModeFlags Visibility;

            public PropInfo(SerializedProperty sprop)
            {
                FromSerializedProperty = true;
                PropertyPath = sprop.propertyPath;
                Group = null;
                Tooltip = null;
                MemberInfo = null;
                Visibility = EditorPlayModeFlags.All;

                MemberInfo = GetFieldInfo(sprop);
                GetCommonMemberProps();
            }

            public PropInfo(PropertyInfo propInfo) : this()
            {
                FromSerializedProperty = false;
                PropertyPath = propInfo.Name;
                Group = null;
                Tooltip = null;
                Visibility = EditorPlayModeFlags.All;

                MemberInfo = propInfo;
                GetCommonMemberProps();
            }

            public void GetCommonMemberProps()
            {
                Group = GetGroup(MemberInfo);
                Tooltip = GetTooltip(MemberInfo);
                Visibility = GetVisibility(MemberInfo);
            }

            public bool IsVisible => !Application.isPlaying && (Visibility & EditorPlayModeFlags.NotPlaying) > 0 ||
                                      Application.isPlaying && (Visibility & EditorPlayModeFlags.Playing) > 0;

            string GetGroup(MemberInfo mi)
            {
                if (mi != null)
                {
                    var group = mi.GetCustomAttributes<GroupAttribute>().FirstOrDefault();
                    if (group != null)
                        return group.Header;

                    // auto-group on certain attributes
                    var depend = mi.GetCustomAttributes<DependAttribute>().FirstOrDefault();
                    if (depend != null)
                        return "Dependencies";
                }
                return null;
            }

            string GetTooltip(MemberInfo mi)
            {
                if (mi != null)
                {
                    var tooltip = mi.GetCustomAttribute<TooltipAttribute>();
                    if (tooltip != null)
                        return tooltip.tooltip;
                }
                return null;
            }

            EditorPlayModeFlags GetVisibility(MemberInfo mi)
            {
                if (mi != null)
                {
                    var visibility = mi.GetCustomAttribute<InspectorVisibilityAttribute>();
                    if (visibility != null)
                        return visibility.Flags;
                }
                return EditorPlayModeFlags.All;
            }


            FieldInfo GetFieldInfo(SerializedProperty sprop)
            {
                var sobj = sprop.serializedObject;
                var obj = sobj.targetObject;
                var objType = obj.GetType();
                return objType.GetField(sprop.propertyPath, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
            }
        }

        public T Target => target as T;

        bool helpDetailsOpen = false;

        public override void OnInspectorGUI()
        {
            serializedObject.Update();

            if (helpTip == null)
            {
                helpTip = new GUIStyle(EditorStyles.miniLabel);
                helpTip.wordWrap = true;
            }

            var helpDetailsWereOpened = helpDetailsOpen;

            // Inspector Help?
            if (!serializedObject.isEditingMultipleObjects)
            {
                var componentHelp = Target.GetType().GetCustomAttribute<InspectorHelpAttribute>();
                if (componentHelp == null)
                {
                    componentHelp = new InspectorHelpAttribute("<<missing InspectorHelp attribute>>",
                                                               "All components that use the ITKEditor should have an InspectorHelp attribute to provide reference documentation.");
                }

                helpDetailsOpen = EditorGUILayout.BeginFoldoutHeaderGroup(helpDetailsOpen, new GUIContent(componentHelp.ShortDescription, helpDetailsOpen ? null : componentHelp.Description), EditorStyles.helpBox);

                var derivedTypes = GetDerivedTypes(Target.GetType());
                var interfaces = GetInterfaces(Target.GetType());

                if (helpDetailsOpen && (derivedTypes.Count > 0 || interfaces.Count > 0))
                {
                    EditorGUILayout.HelpBox(componentHelp.Description, MessageType.Info);
                    EditorGUILayout.BeginVertical(EditorStyles.helpBox);
                    if (derivedTypes.Count > 0)
                    {
                        EditorGUILayout.LabelField("Derived Types:", EditorStyles.boldLabel);
                        foreach (var derivedType in derivedTypes)
                        {
                            EditorGUILayout.BeginHorizontal();
                            var derivedHelp = derivedType.GetCustomAttribute<InspectorHelpAttribute>();
                            GUILayout.Label("  " + FriendlyName(derivedType.Name) + (derivedHelp == null ? string.Empty : ":"),
                                                        GUILayout.ExpandWidth(false));
                            if (derivedHelp != null)
                            {
                                EditorGUILayout.HelpBox(new GUIContent(derivedHelp.ShortDescription, derivedHelp.Description));
                            }
                            EditorGUILayout.EndHorizontal();
                        }
                    }

                    if (interfaces.Count > 0)
                    {
                        EditorGUILayout.LabelField("Interfaces:", EditorStyles.boldLabel);
                        foreach (var interfaceType in interfaces)
                        {
                            EditorGUILayout.BeginHorizontal();
                            var interfaceHelp = interfaceType.GetCustomAttribute<InspectorHelpAttribute>();
                            GUILayout.Label("  " + FriendlyName(interfaceType.Name) + (interfaceHelp == null ? string.Empty : ":"),
                                                        GUILayout.ExpandWidth(false));
                            if (interfaceHelp != null)
                            {
                                EditorGUILayout.HelpBox(new GUIContent(interfaceHelp.ShortDescription, interfaceHelp.Description));
                            }
                            EditorGUILayout.EndHorizontal();
                        }
                    }
                    EditorGUILayout.EndVertical();
                }
                EditorGUILayout.EndFoldoutHeaderGroup();
            }

            foreach (var propInfoGrouping in from propInfo in GetPropInfo()
                                     where propInfo.IsVisible
                                     group propInfo by propInfo.Group into g
                                     orderby g.Key
                                     select g)
            {
                var hasGroup = !string.IsNullOrEmpty(propInfoGrouping.Key);
                var nowOpen = false;
                if (hasGroup && Target)
                {
                    var groupKey = $"{Target.GetType().Name}/{propInfoGrouping.Key}";
                    var wasOpen = SessionState.GetBool(groupKey, false);
                    nowOpen = EditorGUILayout.BeginFoldoutHeaderGroup(wasOpen, propInfoGrouping.Key) || (helpDetailsOpen && !helpDetailsWereOpened);
                    SessionState.SetBool(groupKey, nowOpen);
                }

                if (!hasGroup || nowOpen)
                {
                    foreach (var propInfo in propInfoGrouping)
                    {
                        if (helpDetailsOpen)
                        {
                            EditorGUILayout.BeginVertical(EditorStyles.helpBox);
                            var tooltip = string.IsNullOrEmpty(propInfo.Tooltip) ? "<<missing Tooltip, see code for details>>" : propInfo.Tooltip;
                            EditorGUILayout.LabelField(tooltip, helpTip);
                        }

                        if (propInfo.FromSerializedProperty)
                        {
                            var serializedProp = serializedObject.FindProperty(propInfo.PropertyPath);
                            EditorGUILayout.PropertyField(serializedProp, true);
                        }
                        else
                        {
                            var pi = propInfo.MemberInfo as PropertyInfo;
                            var propValue = pi.GetValue(Target);
                            var canset = pi != null && pi.CanWrite && pi.GetSetMethod(/*nonPublic*/ true).IsPublic;
                            GUI.enabled = canset;
                            var newPropValue = AnyField(propInfo.PropertyPath, propInfo.Tooltip, propValue, pi.PropertyType);
                            if (canset)
                            {
                                var setMethod = pi.GetSetMethod(/*nonPublic*/ true);
                                setMethod.Invoke(Target, new object[] { newPropValue });
                            }
                            GUI.enabled = true;
                        }

                        if (helpDetailsOpen)
                        {
                            EditorGUILayout.EndVertical();
                        }
                    }
                }

                if (hasGroup && Target)
                {
                    EditorGUILayout.EndFoldoutHeaderGroup();
                }
                serializedObject.ApplyModifiedProperties();
            }

            var targetMethods = (from method in Target.GetType().GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                                 let attrib = method.GetCustomAttribute<InspectorActionAttribute>()
                                 where attrib != null && CheckPlayMode(attrib.Flags) && method.GetParameters().Length == 0 /* no parameters supported for now */
                                 select (method, attrib)).ToList();

            var editorMethods = (from method in this.GetType().GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                                 let attrib = method.GetCustomAttribute<InspectorActionAttribute>()
                                 where attrib != null && CheckPlayMode(attrib.Flags) && method.GetParameters().Length == 0 /* no parameters supported for now */
                                 select (method, attrib)).ToList();

            if (targetMethods.Count > 0 || editorMethods.Count > 0)
            {
                var groupKey = $"{Target.GetType().Name}/Actions";
                var wasOpen = SessionState.GetBool(groupKey, false);
                var nowOpen = EditorGUILayout.BeginFoldoutHeaderGroup(wasOpen, "Actions");
                SessionState.SetBool(groupKey, nowOpen);
                if (nowOpen)
                {
                    foreach (var (method, attrib) in targetMethods)
                    {
                        if (GUILayout.Button(ObjectNames.NicifyVariableName(method.Name)))
                        {
                            method.Invoke(Target, new object[] { });
                        }
                    }

                    foreach (var (method, attrib) in editorMethods)
                    {
                        if (GUILayout.Button(ObjectNames.NicifyVariableName(method.Name)))
                        {
                            method.Invoke(this, new object[] { });
                        }
                    }
                }

                EditorGUILayout.EndFoldoutHeaderGroup();
            }

            // write back any changes to serialized properties.
            serializedObject.ApplyModifiedProperties();
        }

        bool CheckPlayMode(EditorPlayModeFlags flags) => !Application.isPlaying && (flags & EditorPlayModeFlags.NotPlaying) > 0 ||
                                                          Application.isPlaying && (flags & EditorPlayModeFlags.Playing) > 0;

        public object AnyField(string propertyPath, string tooltip, object propValue, Type propertyType)
        {
            if (typeof(int).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.IntField(new GUIContent(propertyPath, null, tooltip), (int)propValue);
            }
            if (typeof(long).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.LongField(new GUIContent(propertyPath, null, tooltip), (long)propValue);
            }
            if (typeof(float).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.FloatField(new GUIContent(propertyPath, null, tooltip), (float)propValue);
            }
            if (typeof(double).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.DoubleField(new GUIContent(propertyPath, null, tooltip), (double)propValue);
            }
            if (typeof(bool).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Toggle(new GUIContent(propertyPath, null, tooltip), (bool)propValue);
            }
            if (typeof(string).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.TextField(new GUIContent(propertyPath, null, tooltip), (string)propValue);
            }
            if (typeof(Bounds).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.BoundsField(new GUIContent(propertyPath, null, tooltip), (Bounds)propValue);
            }
            if (typeof(Color).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.ColorField(new GUIContent(propertyPath, null, tooltip), (Color)propValue);
            }
            if (typeof(AnimationCurve).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.CurveField(new GUIContent(propertyPath, null, tooltip), (AnimationCurve)propValue);
            }
            if (typeof(Gradient).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.GradientField(new GUIContent(propertyPath, null, tooltip), (Gradient)propValue);
            }
            if (typeof(Rect).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.RectField(new GUIContent(propertyPath, null, tooltip), (Rect)propValue);
            }
            if (typeof(RectInt).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.RectIntField(new GUIContent(propertyPath, null, tooltip), (RectInt)propValue);
            }
            if (typeof(Vector2).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Vector2Field(new GUIContent(propertyPath, null, tooltip), (Vector2)propValue);
            }
            if (typeof(Vector2Int).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Vector2IntField(new GUIContent(propertyPath, null, tooltip), (Vector2Int)propValue);
            }
            if (typeof(Vector3).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Vector3Field(new GUIContent(propertyPath, null, tooltip), (Vector3)propValue);
            }
            if (typeof(Vector3Int).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Vector3IntField(new GUIContent(propertyPath, null, tooltip), (Vector3Int)propValue);
            }
            if (typeof(Vector4).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.Vector4Field(new GUIContent(propertyPath, null, tooltip), (Vector4)propValue);
            }
            if (typeof(Enum).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.EnumPopup(new GUIContent(propertyPath, null, tooltip), (Enum)propValue);
            }
            if (typeof(UnityEngine.Object).IsAssignableFrom(propertyType))
            {
                return EditorGUILayout.ObjectField(new GUIContent(propertyPath, null, tooltip), propValue as UnityEngine.Object, propertyType, true);
            }
            return null;
        }

        string FriendlyName(string name)
        {
            var index = name.IndexOf("`");
            return index >= 0 ? name.Substring(0, index) : name;
        }

        List<Type> GetDerivedTypes(Type type)
        {
            var result = new List<Type>();
            var baseType = type.BaseType;
            while (baseType != null &&
                   baseType != typeof(object) &&
                   baseType != typeof(MonoBehaviour) &&
                   baseType != typeof(DependBehavior))
            {
                result.Add(baseType);
                baseType = baseType.BaseType;
            }
            return result;
        }

        List<Type> GetInterfaces(Type type)
        {
            var interfaces = new List<Type>(type.GetInterfaces());
            var derivedTypes = GetDerivedTypes(type);
            foreach (var derivedType in derivedTypes)
            {
                interfaces.AddRange(derivedType.GetInterfaces());
            }
            return interfaces;
        }

        IEnumerable<PropInfo> GetPropInfo()
        {
            var iterator = serializedObject.GetIterator();
            var enterChild = true;
            while (iterator.NextVisible(enterChild))
            {
                enterChild = false;
                if ("m_Script" != iterator.propertyPath)
                    yield return new PropInfo(iterator);
            }

            foreach (var propInfo in serializedObject.targetObject.GetType().GetProperties(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic))
            {
                if (propInfo.GetCustomAttribute<InspectorPropertyAttribute>() != null)
                {
                    yield return new PropInfo(propInfo);
                }
            }
        }
    }
#endif

    /// <summary>
    /// Add this to properties to group them.  The ITKEditor will collapsed commonly grouped properties.
    /// </summary>
    [Conditional("UNITY_EDITOR")]
    [AttributeUsage(AttributeTargets.Field | AttributeTargets.Property, Inherited = true, AllowMultiple = false)]
    public class GroupAttribute : Attribute
    {
        public readonly string Header;
        public readonly bool ExpandByDefault;

        public GroupAttribute(string header) { Header = header; ExpandByDefault = false; }
        public GroupAttribute(string header, bool expandByDefault) { Header = header; ExpandByDefault = expandByDefault; }
    }

    /// <summary>
    /// Add this attribute to a component to describe it.  The ITKEditor will display this as a helpbox & tooltip in the inspector.
    /// </summary>
    [Conditional("UNITY_EDITOR")]
    [AttributeUsage(AttributeTargets.Class | AttributeTargets.Interface | AttributeTargets.Method, Inherited = false, AllowMultiple = false)]
    public class InspectorHelpAttribute : Attribute
    {
        public readonly string ShortDescription;
        public readonly string Description;

        public InspectorHelpAttribute(string shortDescription, string description = "") { ShortDescription = shortDescription;  Description = description; }
    }

    /// <summary>
    /// Add this attribute to a property to have the ITKEditor get/set the property from the Inspector
    /// </summary>
    [Conditional("UNITY_EDITOR")]
    [AttributeUsage(AttributeTargets.Property, Inherited = true, AllowMultiple = false)]
    public class InspectorPropertyAttribute : Attribute
    {
    }

    [Flags]
    public enum EditorPlayModeFlags
    {
        NotPlaying = 1 << 0,
        Playing    = 1 << 1,
        All        = -1,
    }

    [Conditional("UNITY_EDITOR")]
    [AttributeUsage(AttributeTargets.Property | AttributeTargets.Field, Inherited = true, AllowMultiple = false)]
    public class InspectorVisibilityAttribute : Attribute
    {
        public InspectorVisibilityAttribute(EditorPlayModeFlags flags = EditorPlayModeFlags.All) { Flags = flags; }
        public EditorPlayModeFlags Flags;
    }

    /// <summary>
    /// Add this attribute to a method to have the ITKEditor provide UI to invoke it form the Inspector
    /// </summary>
    [Conditional("UNITY_EDITOR")]
    [AttributeUsage(AttributeTargets.Method, Inherited = true, AllowMultiple = false)]
    public class InspectorActionAttribute : Attribute
    {
        public InspectorActionAttribute(EditorPlayModeFlags flags = EditorPlayModeFlags.All) { Flags = flags; }
        public EditorPlayModeFlags Flags;
    }
}

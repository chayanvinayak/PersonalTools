using System;
using UnityEngine;
using UnityEditor;

#if UNITY_EDITOR
namespace ITK
{
    [CustomPropertyDrawer(typeof(DependAttribute))]
    public class DependDrawer : PropertyDrawer
    {
        GUIContent icon;

        public override void OnGUI(Rect position, SerializedProperty property, GUIContent label)
        {
            // while running, the depend has already be injected, so just act like a normal property
            if (Application.isPlaying)
            {
                EditorGUI.PropertyField(position, property, label, true);
                return;
            }

            if (icon == null) icon = new GUIContent(Resources.Load<Texture>("Depend"));
            DependAttribute dependAttrib = (DependAttribute)attribute;
            var sourceType = fieldInfo.FieldType;
            var targetObject = property.serializedObject.targetObject;
            object value; DependReason reason; object reasonInfo;

            // Evaluate Depend using reflection
            try
            {
                if (targetObject is IHaveEditModeDependHelper hasHelper)
                {
                    lock (hasHelper.DependHelper)
                    {
                        // we always want to show/edit the serialized form, even if the values have changed at runtime
                        hasHelper.DependHelper.OnBeforeSerialize(targetObject as Component);
                        (value, reason, reasonInfo) = Depend.EvaluateDependWithReason(targetObject, fieldInfo, dependAttrib);
                    }
                }
                else
                {
                    (value, reason, reasonInfo) = Depend.EvaluateDependWithReason(targetObject, fieldInfo, dependAttrib);
                }

                var effectiveFlags = dependAttrib.Flags;
                if ((effectiveFlags & DependFlags.Default) != 0)
                {

                    if ((Depend.IsComponent(sourceType) || sourceType.IsInterface))
                        effectiveFlags |= DependFlags.DefaultComponent;
                    else
                        effectiveFlags |= DependFlags.DefaultProvided;
                }

                // Draw icon & tooltip
                var color = GUI.color;
                GUI.color = GetColorForReason(reason, color, (effectiveFlags & DependFlags.Optional) == 0);
                icon.tooltip = "ITK Depend Field\n-=-=-=-=-=-=-=-\n\n";
                if (property.serializedObject.isEditingMultipleObjects)
                {
                    icon.tooltip += "Multi-object editing not yet supported.";
                }
                else
                {
                    icon.tooltip += ReasonToDescription(effectiveFlags, reason, reasonInfo);
                    if (dependAttrib.FilterMethodName != null)
                        icon.tooltip += "\nFiltered by: " + dependAttrib.FilterMethodName;
                    if (dependAttrib.ResolveAfter != null)
                        icon.tooltip += "\nDependent on: " + dependAttrib.ResolveAfter;
                    if (dependAttrib.GameObjectName != null)
                        icon.tooltip += "\nNamed: " + dependAttrib.GameObjectName;
                }

                var iconWidth = 16f;
                var iconSpace = iconWidth + 4f;
                EditorGUI.LabelField(new Rect(position.min, new Vector2(iconWidth * 2, iconWidth)), icon); // no idea why I need the * 2...without it the icon is like 1px
                // subtract the icon size from the label portion
                position.min = new Vector2(position.min.x + iconSpace, position.min.y);
                position.size = new Vector2(position.size.x - iconSpace, position.size.y);
                EditorGUIUtility.labelWidth -= iconSpace;
                // ...down below I do EditorGUI.PropertyField(position, property, label, true);
                GUI.color = color;

                // Draw Field
                var propLabel = EditorGUI.BeginProperty(position, label, property);
                if (property.serializedObject.isEditingMultipleObjects)
                    EditorGUI.showMixedValue = true;
                if (Depend.IsObject(sourceType))
                {
                    EditorGUI.BeginChangeCheck();
                    var oldStyle = EditorStyles.label.fontStyle;
                    EditorStyles.label.fontStyle = reason == DependReason.FromExplicit ? FontStyle.Normal : FontStyle.Italic;
                    var obj = EditorGUI.ObjectField(position, propLabel, value as UnityEngine.Object, sourceType, true);
                    EditorStyles.label.fontStyle = oldStyle;
                    if (EditorGUI.EndChangeCheck())
                    {
                        if (targetObject is IHaveEditModeDependHelper hasHelper2)
                        {
                            lock (hasHelper2.DependHelper)
                            {
                                // we must let the DependHelper know that we're changing the serialized value so it doesn't restore the old value.
                                var index = hasHelper2.DependHelper.SetSerializedValue(targetObject as Component, property.name, obj);
                                if (index >= 0)
                                {
                                    // we need to dig into the serialized values so they don't deserialize our old values
                                    var piv = property.serializedObject.FindProperty("dependHelper").FindPropertyRelative("preInjectValues");
                                    if (piv != null)
                                    {
                                        var pivi = piv.GetArrayElementAtIndex(index);
                                        if (pivi != null)
                                            pivi.objectReferenceValue = obj;
                                    }
                                }
                                property.objectReferenceValue = obj;
                            }
                        }
                        else
                        {
                            property.objectReferenceValue = obj;
                        }
                    }
                }
                else
                {
                    GUI.enabled = false;
                    if (!property.serializedObject.isEditingMultipleObjects)
                    {
                        fieldInfo.SetValue(targetObject, value);
                        property.serializedObject.Update();
                    }
                    EditorGUI.PropertyField(position, property, label, true);
                    GUI.enabled = true;
                }
                EditorGUI.showMixedValue = false;
                EditorGUI.EndProperty();
            }
            catch(Exception e)
            {
                if (e is ExitGUIException) throw e; // unity annoyingly uses an exception for control flow

                // don't let exceptions escape or the rest of the component will be borked
                Debug.LogError($"{targetObject.name} ({property.name}): {e.Message}\n{e.StackTrace}\n{e.InnerException?.Message}");
            }
        }

        string ReasonToDescription(DependFlags flags, DependReason reason, object reasonInfo)
        {
            var desc = "";

            var failure = Depend.GetFailureDescription(flags, reason, reasonInfo);
            if (failure != null)
            {
                return failure + "\n";
            }

            desc += (reason == DependReason.FromExplicit ? "✔ found by " : "✖ not found by ") + "explicitly set property.\n";
            if (reason == DependReason.FromExplicit) return desc;
            if (reason == DependReason.FromCache)
            {
                desc += "✔ found in cache\n";
                return desc;
            }

            if ((flags & DependFlags.Sibling) != 0)
            {
                desc += (reason == DependReason.FromSibling ? "✔ found on " : "✖ not found on ") + "sibling.\n";
                if (reason == DependReason.FromSibling) return desc;
            }

            if ((flags & DependFlags.ProvidedSibling) != 0)
            {
                desc += (reason == DependReason.FromSiblingProvider ? "✔ found on " : "✖ not found on ") + "IProvide from sibling.\n";
                if (reason == DependReason.FromSiblingProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Parent) != 0)
            {
                desc += (reason == DependReason.FromParent ? "✔ found on " : "✖ not found on ") + "parent.\n";
                if (reason == DependReason.FromParent) return desc;
            }

            if ((flags & DependFlags.ProvidedParent) != 0)
            {
                desc += (reason == DependReason.FromParentProvider ? "✔ found on " : "✖ not found on ") + "IProvide from parent.\n";
                if (reason == DependReason.FromParentProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.SiblingGameObject) != 0)
            {
                desc += (reason == DependReason.FromSiblingGameObject ? "✔ found on " : "✖ not found on ") + "sibling game object.\n";
                if (reason == DependReason.FromSiblingGameObject) return desc;
            }

            if ((flags & DependFlags.ProvidedSiblingGameObject) != 0)
            {
                desc += (reason == DependReason.FromSiblingGameObjectProvider ? "✔ found in " : "✖ not found in ") + "IProvide from sibling game object.\n";
                if (reason == DependReason.FromSiblingGameObjectProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Ancestor) != 0)
            {
                desc += (reason == DependReason.FromAncestor ? "✔ found in " : "✖ not found in ") + "ancestors.\n";
                if (reason == DependReason.FromAncestor) return desc;
            }

            if ((flags & DependFlags.ProvidedAncestor) != 0)
            {
                desc += (reason == DependReason.FromAncestorProvider ? "✔ found in " : "✖ not found in ") + "IProvide from ancestors.\n";
                if (reason == DependReason.FromAncestorProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Children) != 0)
            {
                desc += (reason == DependReason.FromChildren ? "✔ found in " : "✖ not found in ") + "children.\n";
                if (reason == DependReason.FromChildren) return desc;
            }

            if ((flags & DependFlags.ProvidedChildren) != 0)
            {
                desc += (reason == DependReason.FromDescendantProvider ? "✔ found in " : "✖ not found in ") + "IProvide from children.\n";
                if (reason == DependReason.FromDescendantProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Descendant) != 0)
            {
                desc += (reason == DependReason.FromDescendant ? "✔ found in " : "✖ not found in ") + "descendants.\n";
                if (reason == DependReason.FromDescendant) return desc;
            }

            if ((flags & DependFlags.ProvidedDescendant) != 0)
            {
                desc += (reason == DependReason.FromDescendantProvider ? "✔ found in " : "✖ not found in ") + "IProvide from descendants.\n";
                if (reason == DependReason.FromDescendantProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Scene) != 0)
            {
                desc += (reason == DependReason.FromScene ? "✔ found in " : "✖ not found in ") + "scene.\n";
                if (reason == DependReason.FromScene) return desc;
            }

            if ((flags & DependFlags.ProvidedScene) != 0)
            {
                desc += (reason == DependReason.FromSceneProvider ? "✔ found in " : "✖ not found in ") + "IProvide from scene.\n";
                if (reason == DependReason.FromSceneProvider)
                {
                    desc += "\nProvided by: " + reasonInfo;
                    return desc;
                }
            }

            if ((flags & DependFlags.Create) != 0)
            {
                desc += "✔ will create automatically!\n";
                if (reason == DependReason.FromCreation) return desc;
            }

            if ((flags & DependFlags.Optional) != 0)
            {
                desc += "✔ not found - optional (code should check for null).\n";
            }

            return desc;
        }

        Color GetColorForReason(DependReason reason, Color defaultColor, bool isRequired)
        {
            switch (reason)
            {
                case DependReason.FromExplicit:
                    return defaultColor;
                case DependReason.FromCache:
                    return Color.Lerp(defaultColor, Color.green, 0.35f);
                case DependReason.FromSibling:
                    return Color.Lerp(defaultColor, Color.green, 0.35f);
                case DependReason.FromSiblingProvider:
                    return Color.Lerp(defaultColor, Color.green, 0.5f);
                case DependReason.FromParent:
                    return Color.Lerp(defaultColor, Color.green, 0.75f);
                case DependReason.FromParentProvider:
                    return Color.Lerp(defaultColor, Color.green, 0.85f);
                case DependReason.FromAncestor:
                    return Color.Lerp(defaultColor, Color.yellow, 0.35f);
                case DependReason.FromAncestorProvider:
                    return Color.Lerp(defaultColor, Color.yellow, 0.5f);
                case DependReason.FromChildren:
                    return Color.Lerp(defaultColor, Color.yellow, 0.75f);
                case DependReason.FromChildrenProvider:
                    return Color.Lerp(defaultColor, Color.yellow, 0.85f);
                case DependReason.FromSiblingGameObject:
                    return Color.Lerp(defaultColor, Color.yellow, 0.75f);
                case DependReason.FromSiblingGameObjectProvider:
                    return Color.Lerp(defaultColor, Color.yellow, 0.85f);
                case DependReason.FromDescendant:
                    return Color.Lerp(defaultColor, Color.magenta, 0.35f);
                case DependReason.FromDescendantProvider:
                    return Color.Lerp(defaultColor, Color.magenta, 0.5f);
                case DependReason.FromScene:
                    return Color.Lerp(defaultColor, Color.blue, 0.35f);
                case DependReason.FromSceneProvider:
                    return Color.Lerp(defaultColor, Color.blue, 0.5f);
                case DependReason.FromCreation:
                    return Color.Lerp(defaultColor, Color.cyan, 0.35f);
                case DependReason.NotFound:
                    return Color.Lerp(defaultColor, Color.red, isRequired ? 0.75f : 0.35f);
            }
            return Color.red;
        }
    }
}
#endif

namespace ITK
{
    public class DependAttribute : PropertyAttribute
    {
        public DependFlags Flags = DependFlags.Default;
        public string GameObjectName; // filters on the name of the game object.  This is more cache friendly than an arbitrary FilterMethodName.
        public string FilterMethodName; // we can't put functions in an attribute so we have to put the name here and call it with reflection.
        public string ResolveAfter; // if a filter is dependent on another [Depend] property, this needs to be evaluated first.
    }
}

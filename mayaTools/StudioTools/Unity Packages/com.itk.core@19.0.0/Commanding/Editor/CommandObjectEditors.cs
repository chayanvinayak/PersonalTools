using UnityEngine;
using UnityEditor;
using System.Collections.Generic;

namespace ITK
{
#if UNITY_EDITOR
    [CustomEditor(typeof(ITKCommand))]
    [CanEditMultipleObjects]
    public class ITKCommandEditor : ITKEditor<ITKCommand> 
    {
        public override void OnInspectorGUI()
        {
            if (targets.Length == 1)
            {
                base.OnInspectorGUI();
                EditorGUILayout.Space();
            }
            else
            {
                foreach (var obj in targets)
                {
                    var command = obj as ITKCommand;
                    EditorGUILayout.LabelField(command.name, GUILayout.ExpandWidth(true));
                }
            }
            
            if (GUILayout.Button("Create Command Set"))
            {
                CommandEditorUtils.CreateSetFromCommands(targets);
            }

            if (GUILayout.Button("Create Command Binding"))
            {
                CommandEditorUtils.CreateBindingFromCommands(targets);
            }
        }
    }


    public class CommandDragDropEditor<T> : ITKEditor<T> where T : UnityEngine.Object
    {
        GUIStyle style;
        public override void OnInspectorGUI()
        {
            base.OnInspectorGUI();
            EditorGUILayout.Space();
            AddCommandDrop();
        }

        //Add an area that supports draging/droping commands
        public void AddCommandDrop()
        {
            if (style == null)
            {
                style = new GUIStyle(GUI.skin.box);
                style.normal.textColor = Color.white;
            }

            var dropArea = GUILayoutUtility.GetRect(0.0f, 100.0f, GUILayout.ExpandWidth(true));
            GUI.Box(dropArea, "Drag/Drop To Add Commands", style);

            var currentEvent = Event.current;
            if (currentEvent.type != EventType.DragPerform && currentEvent.type != EventType.DragUpdated)
                return;
            if (!CommandEditorUtils.ValidateOnlyCommands(DragAndDrop.objectReferences))
                return;
            if (!dropArea.Contains(currentEvent.mousePosition))
                return;

            if (currentEvent.type == EventType.DragUpdated)
            {
                DragAndDrop.visualMode = DragAndDropVisualMode.Link;
            }
            else
            {
                DragAndDrop.AcceptDrag();
                OnDropCommands();
            }
        }

        public virtual void OnDropCommands()
        {
        }
    }

    [CustomEditor(typeof(CommandSet))]
    public class CommandSetEditor : CommandDragDropEditor<CommandSet>
    {
        public override void OnDropCommands()
        {
            if (Target.Commands == null)
                Target.Commands = new List<ITKCommand>();

            foreach (var obj in DragAndDrop.objectReferences)
            {
                var command = obj as ITKCommand;
                if (Target.Commands.Contains(command))
                    continue;
                Target.Commands.Add(command);
            }
        }
    }


    [CustomEditor(typeof(CommandBinding))]
    public class CommandBindingEditor : CommandDragDropEditor<CommandBinding>
    {
        public override void OnDropCommands()
        {
            if (Target.Commands == null)
                Target.Commands = new List<CommandBinding.CommandInfo>();

            foreach (var obj in DragAndDrop.objectReferences)
            {
                var command = obj as ITKCommand;
                if (Target.Commands.Exists(info => info.Command == command))
                    continue;

                Target.Commands.Add(new CommandBinding.CommandInfo()
                {
                    Command = command,
                    AdapterParams = new CommandArgAdapterParams(),
                    Weight = 1f
                });
            }
        }

        public override void OnInspectorGUI()
        {
            Target.ValidateBinding();
            base.OnInspectorGUI();
        }
    }

    [CustomPropertyDrawer(typeof(CommandArgAdapterParams))]
    public class CommandArgAdapterEditor : PropertyDrawer
    {
        private SerializedProperty GetParamProperty(CommandArgAdapterType type, SerializedProperty parentProp)
        {
            if (type == CommandArgAdapterType.Vec2ToFloat)
                return parentProp.FindPropertyRelative("Vec2ToFloatParams");

            return null;
        }

        public override float GetPropertyHeight(SerializedProperty prop,
                                             GUIContent label)
        {
            var typeProp = prop.FindPropertyRelative("AdapterType");
            var adapterType = (CommandArgAdapterType)typeProp.enumValueIndex;
            var paramProp = GetParamProperty(adapterType, prop);
            float height = 0f;
            if (paramProp != null)
            {
                height = EditorGUI.GetPropertyHeight(paramProp, label);
            }

            return base.GetPropertyHeight(typeProp, label) + height;
        }

        public override void OnGUI(Rect position, SerializedProperty prop, GUIContent label)
        {
            var label2 = EditorGUI.BeginProperty(position, new GUIContent("Adapter Type"), prop);
            var typeProp = prop.FindPropertyRelative("AdapterType");
            var typeHeight = EditorGUI.GetPropertyHeight(typeProp, label2);
            Rect typeRect = new Rect(position.x, position.y, position.width, typeHeight);
            EditorGUI.PropertyField(typeRect, typeProp, label2);

            CommandArgAdapterType adapterType = (CommandArgAdapterType)typeProp.enumValueIndex;
            Rect detailRect = new Rect(position.x + 20, position.y + typeHeight, position.width - 20, position.height - typeHeight);
            var paramProp = GetParamProperty(adapterType, prop);
            if (paramProp != null)
            {
                EditorGUI.PropertyField(detailRect, paramProp, true);
            }

            EditorGUI.EndProperty();
        }
    }


    [CustomPropertyDrawer(typeof(CommandArgProcessorParams))]
    public class CommandArgProcessorEditor : PropertyDrawer
    {
        private SerializedProperty GetParamProperty(CommandArgProcessorType type, SerializedProperty parentProp)
        {
            switch(type)
            {
                case CommandArgProcessorType.Normalize:
                    return parentProp.FindPropertyRelative("NormalizeParams");
                case CommandArgProcessorType.Scale:
                    return parentProp.FindPropertyRelative("ScaleParams");
                
                default:
                    return null;
            }
        }

        public override float GetPropertyHeight(SerializedProperty prop,
                                             GUIContent label)
        {
            var typeProp = prop.FindPropertyRelative("ProcessorType");
            var processorType = (CommandArgProcessorType)typeProp.enumValueIndex;
            var paramProp = GetParamProperty(processorType, prop);
            float height = 0f;
            if (paramProp != null)
            {
                height = EditorGUI.GetPropertyHeight(paramProp, label);
            }

            return base.GetPropertyHeight(typeProp, label) + height;
        }

        public override void OnGUI(Rect position, SerializedProperty prop, GUIContent label)
        {
            var label2 = EditorGUI.BeginProperty(position, new GUIContent("Processor Type"), prop);
            var typeProp = prop.FindPropertyRelative("ProcessorType");
            var typeHeight = EditorGUI.GetPropertyHeight(typeProp, label2);
            Rect typeRect = new Rect(position.x, position.y, position.width, typeHeight);
            EditorGUI.PropertyField(typeRect, typeProp, label2);

            var processorType = (CommandArgProcessorType)typeProp.enumValueIndex;
            Rect detailRect = new Rect(position.x + 20, position.y + typeHeight, position.width - 20, position.height - typeHeight);
            var paramProp = GetParamProperty(processorType, prop);
            if (paramProp != null)
            {
                EditorGUI.PropertyField(detailRect, paramProp, true);
            }

            EditorGUI.EndProperty();
        }
    }

    [CustomPropertyDrawer(typeof(CommandRateLimiterParams))]
    public class CommandRateLimiterEditor : PropertyDrawer
    {
        private SerializedProperty GetParamProperty(CommandRateLimiterType type, SerializedProperty parentProp)
        {
            switch (type)
            {
                case CommandRateLimiterType.Discrete:
                    return parentProp.FindPropertyRelative("DiscreteParams");
                case CommandRateLimiterType.Repeating:
                    return parentProp.FindPropertyRelative("RepeatingParams");
                default:
                    return null;
            }
        }

        public override float GetPropertyHeight(SerializedProperty prop,
                                             GUIContent label)
        {
            var typeProp = prop.FindPropertyRelative("LimiterType");
            var limiterType = (CommandRateLimiterType)typeProp.enumValueIndex;
            var paramProp = GetParamProperty(limiterType, prop);
            float height = 0f;
            if (paramProp != null)
            {
                height = EditorGUI.GetPropertyHeight(paramProp, label);
            }

            return base.GetPropertyHeight(typeProp, label) + height;
        }

        public override void OnGUI(Rect position, SerializedProperty prop, GUIContent label)
        {
            var label2 = EditorGUI.BeginProperty(position, new GUIContent("Rate Limiting"), prop);
            var typeProp = prop.FindPropertyRelative("LimiterType");
            var typeHeight = EditorGUI.GetPropertyHeight(typeProp, label2);
            Rect typeRect = new Rect(position.x, position.y, position.width, typeHeight);
            EditorGUI.PropertyField(typeRect, typeProp, label2);

            var limiterType = (CommandRateLimiterType)typeProp.enumValueIndex;
            Rect detailRect = new Rect(position.x + 20, position.y + typeHeight, position.width - 20, position.height - typeHeight);
            var paramProp = GetParamProperty(limiterType, prop);
            if (paramProp != null)
            {
                EditorGUI.PropertyField(detailRect, paramProp, true);
            }

            EditorGUI.EndProperty();
        }
    }
#endif
}

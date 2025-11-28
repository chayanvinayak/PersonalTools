using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
#if UNITY_EDITOR
    [CustomPropertyDrawer(typeof(CommandHandler.CommandEventStruct))]
    public class CommandEventEditor : PropertyDrawer
    {
        private SerializedProperty GetEventProperty(ITKCommand command, SerializedProperty parentProp)
        {
            if (command is FloatCommand)
                return parentProp.FindPropertyRelative("FloatHandler");
            else if (command is Vec2Command)
                return parentProp.FindPropertyRelative("Vec2Handler");
            else
                return parentProp.FindPropertyRelative("VoidHandler");
        }

        public override float GetPropertyHeight(SerializedProperty prop,
                                             GUIContent label)
        {
            var commandProp = prop.FindPropertyRelative("Command");
            var command = (ITKCommand)commandProp.objectReferenceValue;
            var eventProp = GetEventProperty(command, prop);
            var captureProp = prop.FindPropertyRelative("CaptureInput");
            return base.GetPropertyHeight(commandProp, label) +
                EditorGUI.GetPropertyHeight(eventProp, label) +
                EditorGUI.GetPropertyHeight(captureProp, label);
        }

        public override void OnGUI(Rect position, SerializedProperty prop, GUIContent label)
        {
            var label2 = EditorGUI.BeginProperty(position, label, prop);
            var commandProp = prop.FindPropertyRelative("Command");
            var typeHeight = EditorGUI.GetPropertyHeight(commandProp, label2);
            Rect typeRect = new Rect(position.x, position.y, position.width, typeHeight);
            EditorGUI.PropertyField(typeRect, commandProp, label2);

            var captureProp = prop.FindPropertyRelative("CaptureInput");
            var captureHeight = EditorGUI.GetPropertyHeight(captureProp, label);
            Rect captureRect = new Rect(position.x, position.y + typeHeight, position.width, captureHeight);
            EditorGUI.PropertyField(captureRect, captureProp);

            ITKCommand command = (ITKCommand)commandProp.objectReferenceValue;
            var eventProp = GetEventProperty(command, prop);
            Rect detailRect = new Rect(position.x + 20, position.y + typeHeight + captureHeight, position.width - 20, position.height - typeHeight - captureHeight);
            EditorGUI.PropertyField(detailRect, eventProp, new GUIContent(command.name), true);
            
            EditorGUI.EndProperty();
        }
    }
#endif

    public class CommandHandler : DependBehavior, ICommandHandler
    {
        [Serializable]
        public struct CommandEventStruct : ICommandArgVisitor
        {
            public ITKCommand Command;
            public bool CaptureInput;
            
            public UnityEvent<CommandArgs> VoidHandler;
            public UnityEvent<FloatCommandArgs> FloatHandler;
            public UnityEvent<Vec2CommandArgs> Vec2Handler;

            public void Invoke(CommandArgs args)
            {
                args.InputCaptured = CaptureInput;
                args.Accept(this);
            }

            public void Visit(CommandArgs a) => VoidHandler?.Invoke(a);
            public void Visit(FloatCommandArgs a) => FloatHandler?.Invoke(a);
            public void Visit(Vec2CommandArgs a) => Vec2Handler?.Invoke(a);
        }

        [HideInInspector]
        public CommandSet HandledCommands;

        [SerializeField]
        [HideInInspector]
        protected List<CommandEventStruct> CommandActions = new List<CommandEventStruct>();

        public virtual bool CanHandleCommand(ITKCommand command) => HandledCommands && HandledCommands.Commands.Contains(command);

        public virtual void OnCommand(CommandArgs args)
        {
            CommandActions.Find((item) => item.Command == args.Command).Invoke(args);
        }

        private bool CheckCommandMismatch()
        {
            if (HandledCommands == null)
                return CommandActions.Count > 0;

            if (HandledCommands.Commands.Count != CommandActions.Count)
                return true;

            for (int i = 0; i < HandledCommands.Commands.Count; ++i)
            {
                if (CommandActions[i].Command != HandledCommands.Commands[i])
                    return true;
            }
            return false;
        }

        protected void ValidateCommandActions()
        {
            if (CheckCommandMismatch())
            {
                var oldCommandActions = new List<CommandEventStruct>(CommandActions);
                CommandActions.Clear();
                if (HandledCommands == null)
                    return;

                foreach (var command in HandledCommands.Commands)
                {
                    var old = oldCommandActions.Find((item) => item.Command == command);
                    if (old.Command == null)
                    {
                        old.CaptureInput = true;
                        old.Command = command;
                    }
                    CommandActions.Add(old);
                }
            }
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(CommandHandler))]
        public class CommandHandlerEditor : ITKEditor<CommandHandler>
        {
            public override void OnInspectorGUI()
            {
                Target.ValidateCommandActions(); //OnValidate not sufficient in case you edit the commandset directly.
                base.OnInspectorGUI();

                EditorGUILayout.Space(5);
                var handledCommandProperty = serializedObject.FindProperty("HandledCommands");
                EditorGUILayout.PropertyField(handledCommandProperty);

                if (Target.CommandActions.Count > 0)
                {
                    var commandActionProperty = serializedObject.FindProperty("CommandActions");
                    EditorGUILayout.PropertyField(commandActionProperty);
                }
                serializedObject.ApplyModifiedProperties();
            }
        }
#endif
    }
}

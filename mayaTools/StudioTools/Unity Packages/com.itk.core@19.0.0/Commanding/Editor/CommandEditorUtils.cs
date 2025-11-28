using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using System.IO;

namespace ITK
{
#if UNITY_EDITOR
    public class CommandEditorUtils
    {
        public static bool IsCommandType(UnityEngine.Object toCheck)
        {
            return typeof(ITKCommand).IsAssignableFrom(toCheck.GetType());
        }

        //Check that we only have commands in this array, and have at least 1.
        public static bool ValidateOnlyCommands(UnityEngine.Object[] objects)
        {
            if (objects == null || objects.Length == 0)
                return false;

            foreach (var selected in objects)
            {
                if (!IsCommandType(selected))
                    return false;
            }
            return true;
        }

        //Create Command Bindings from given command list
        public static void CreateBindingFromCommands(UnityEngine.Object[] objects)
        {
            if (!ValidateOnlyCommands(objects))
                return;

            CommandBinding newBinding = ScriptableObject.CreateInstance<CommandBinding>();
            newBinding.Commands = new List<CommandBinding.CommandInfo>();
            foreach (var commmand in objects)
            {
                newBinding.Commands.Add(new CommandBinding.CommandInfo()
                {
                    Command = commmand as ITKCommand,
                    AdapterParams = new CommandArgAdapterParams(),
                    Weight = 1
                });
            }

            var name = objects.Length == 1 ? objects[0].name + "Binding" : "NewBinding";
            var assetPath = GetUniqueAssetPath(AssetDatabase.GetAssetPath(objects[0]), name);
            AssetDatabase.CreateAsset(newBinding, assetPath);
        }

        //Create Command Set from given command list
        public static void CreateSetFromCommands(UnityEngine.Object[] objects)
        {
            if (!ValidateOnlyCommands(objects))
                return;

            CommandSet newSet = ScriptableObject.CreateInstance<CommandSet>();
            newSet.Commands = new List<ITKCommand>();
            foreach (var commmand in objects)
                newSet.Commands.Add(commmand as ITKCommand);

            var name = objects.Length == 1 ? objects[0].name + "Set" : "NewSet";
            var assetPath = GetUniqueAssetPath(AssetDatabase.GetAssetPath(objects[0]), name);
            AssetDatabase.CreateAsset(newSet, assetPath);
        }

        //Given a full asset path, return a new path with the new chosen asset name. Version if it exists already
        //ie    Assets/Commands/Play.asset => Assets/Commands/newAssetName.asset
        public static string GetUniqueAssetPath(string fullPath, string newAssetName)
        {
            string dir = Path.GetDirectoryName(fullPath);
            string oldName = Path.GetFileNameWithoutExtension(fullPath);
            string extension = Path.GetExtension(fullPath);

            string unversionedName = Path.Combine(dir, newAssetName);
            string newPath = unversionedName + extension;
            for (int i = 1; ; ++i)
            {
                if (!File.Exists(newPath))
                    return newPath;
                newPath = unversionedName + i + extension;
            }
        }
    }
#endif
}

//-----------------------------------------------------------------------
// <copyright file="AssetBundleExporter.cs" company="Playdom, Inc">
//     Copyright (c) 2013 Playdom, Inc. All rights reserved.
// </copyright>
// <contact>Adam "Bread" Slesinger</contact>
//-----------------------------------------------------------------------
using UnityEditor;
using UnityEngine;
using System.IO;
using System.Collections.Generic;

namespace ShaderUtils
{
	public class AssetBundleExporter
	{
	    private static string BUNDLE_PATH_ART = System.Environment.CurrentDirectory +
	        "/../../../../../starts-art/Assetbundles/";
	    private static string BUNDLE_PATH_GAME = System.Environment.CurrentDirectory +
	        "/../../../../../starts-game-assets/develop/assetbundles/";
	    private static string IOS_BUNDLE_PATH = "ios/";
	    private static string ANDROID_BUNDLE_PATH = "android/";
	    private static string WEBPLAYER_BUNDLE_PATH = "webplayer/";
	    private static string ASSETBUNDLE_EXT = ".assetbundle";
	    private static string selectedPath;
	    private static bool individualExports;
	    private static Dictionary<string,string[]> DirAndFileDictionary = 
	        new Dictionary<string,string[]>();

	    [MenuItem("Assets/Build AssetBundle - iOS", false, 1)]
	    static public void ExportSelectionIos()
	    {
	        ProcessSelection(IOS_BUNDLE_PATH, BuildTarget.iPhone);
	    }

	    [MenuItem("Assets/Build AssetBundle - Android", false, 2)]
	    static public void ExportSelectionAndroid()
	    {
	        ProcessSelection(ANDROID_BUNDLE_PATH, BuildTarget.Android);
	    }
	    
	    [MenuItem("Assets/Build AssetBundle - WebPlayer", false, 2)]
	    static public void ExportSelectionWebPlayer()
	    {
	        ProcessSelection(WEBPLAYER_BUNDLE_PATH, BuildTarget.WebPlayer);
	    }

	    static void ProcessSelection(string BUNDLE_PATH, BuildTarget BUILD_TARGET)
	    {
	        SetExportPath();
	        Object[] selection = Selection.GetFiltered(typeof(Object), SelectionMode.DeepAssets);
	    
	        if (selection.Length == 0)
	        {
	            Debug.Log("You need to select at least one prefab for export!");
	            return;
	        }
	        else if (selection.Length > 1)
	            {
	                individualExports = EditorUtility.DisplayDialog(
	                "Mutli vs. Single Bundle Export?",
	                "Would you like to export the selected items as a SINGLE bundle," +
	                    "or multiple INDIVIDUAL bundles?",
	                "Individual Bundles",
	                "Single Bundle");
	        
	                if (individualExports)
	                {
	                    foreach (Object item in selection)
	                    {
	                        ExportBundle(item,
	                        selectedPath + BUNDLE_PATH + item.name + ASSETBUNDLE_EXT,
	                        BUILD_TARGET);
	                    }
	                }
	                else
	                {
	                    string filePath = EditorUtility.SaveFilePanel(
	                    "Choose a Bundle name.",
	                    selectedPath + BUNDLE_PATH,
	                    selection[0].name + ASSETBUNDLE_EXT,
	                    "assetbundle");
	                    ExportCombinedBundle(selection, filePath,
	                    BUILD_TARGET);
	                }
	            }
	            else
	            {
	                ExportBundle(selection[0],
	                selectedPath + BUNDLE_PATH + selection[0].name + ASSETBUNDLE_EXT,
	                BUILD_TARGET);
	            }
	    }

	    [MenuItem("Assets/Build AssetBundle(s) - All Platforms", false, 3)]
	    static public void ExportSelectionAll()
	    {
	        SetExportPath();

	        List<BuildTarget> targets = new List<BuildTarget>();
	        targets.Add(BuildTarget.Android);
	        targets.Add(BuildTarget.iPhone);
	        targets.Add(BuildTarget.WebPlayer);

	        // Ensure that the current build target is the first target in the
	        // list to minimize the amount of asset re-importing that is done.
	        // Whichever was used last will be used first in the subsequent export
	        for (int i = 0; i < targets.Count; i++)
	        {
	            if (targets[i] == EditorUserBuildSettings.activeBuildTarget)
	            {
	                if (i != 0)
	                {
	                    targets.Insert(0, targets[i]);
	                    targets.RemoveAt(i + 1);
	                }
	                break;
	            }
	        }

	        Object[] selection = Selection.GetFiltered(typeof(Object), SelectionMode.DeepAssets);
	        if (selection.Length < 1)
	        {
	            Debug.Log("No prefabs were selected to bundle!");
	            return;
	        }

	        // Store prefab objects in a new array for multiple target
	        // exports. When the editor re-imports assets for a new target,
	        // the selection is lost.
	        Object[] prefabs = new Object[selection.Length];
	        for (int i = 0; i < selection.Length; i++)
	        {
	            prefabs[i] = selection[i];
	        }

	        if (selection.Length > 1)
	        {
	            // Ask if user wants multi or single bundle export.
	            individualExports = EditorUtility.DisplayDialog(
	            "Mutli vs. Single Bundle Export?",
	            "Would you like to export the selected items as a SINGLE bundle," +
	                "or multiple INDIVIDUAL bundles?",
	            "Individual Bundles",
	            "Single Bundle");
	        }
	        else if (selection.Length == 1)
	            {
	                individualExports = true;
	            }

	        // If they do want combined export, ask them for a name:
	        string bundleName = "";
	        if (!individualExports)
	        {
	            string filePath = EditorUtility.SaveFilePanel(
	                "Choose a Bundle name.",
	                selectedPath + IOS_BUNDLE_PATH,
	                selection[0].name + ASSETBUNDLE_EXT,
	                "assetbundle");

	            if (filePath != null)
	            {
	                bundleName = Path.GetFileNameWithoutExtension(filePath);
	            }
	            else
	            {
	                Debug.Log("No bundle name selected! Aborted.");
	                return;
	            }
	        }

	        for (int i = 0; i < targets.Count; i++)
	        {
	            Debug.Log("Exporting bundles for " + targets[i]);

	            EditorUserBuildSettings.SwitchActiveBuildTarget(targets[i]);
	            
	            if (individualExports)
	            {
	                // Exporting individual bundles!
	                for (int j = 0; j < prefabs.Length; j++)
	                {
	                    Debug.Log("Exporting " + prefabs[j].name);

	                    string path = "";
	                    path = TargetPath(targets[i]);
	                    ExportBundle(prefabs[j], path + prefabs[j].name + ASSETBUNDLE_EXT, targets[i]);
	                }
	            }
	            else
	            {
	                // Exporting combined bundle!
	                Debug.Log("Exporting combined bundle " + bundleName);
	                
	                string path = "";
	                path = TargetPath(targets[i]);
	                ExportCombinedBundle(prefabs, path + bundleName + ASSETBUNDLE_EXT, targets[i]);
	            }
	        }
	        // Always reset target to iOS when done
	        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTarget.iPhone);

	        EditorUtility.DisplayDialog("Export complete!", "Wasn't that easy?", "OK", "");
	    }

	    [MenuItem("Assets/Build AssetBundle(s) by FOLDER", false, 3)]
	    static public void ExportFolderSelectionAll()
	    {
	        SetExportPath();
	        
	        List<BuildTarget> targets = new List<BuildTarget>();
	        targets.Add(BuildTarget.Android);
	        targets.Add(BuildTarget.iPhone);
	        targets.Add(BuildTarget.WebPlayer);
	        
	        // Ensure that the current build target is the first target in the
	        // list to minimize the amount of asset re-importing that is done.
	        // Whichever was used last will be used first in the subsequent export
	        for (int i = 0; i < targets.Count; i++)
	        {
	            if (targets[i] == EditorUserBuildSettings.activeBuildTarget)
	            {
	                if (i != 0)
	                {
	                    targets.Insert(0, targets[i]);
	                    targets.RemoveAt(i + 1);
	                }
	                break;
	            }
	        }

	        // Store prefab objects in a new array for multiple target
	        // exports. When the editor re-imports assets for a new target,
	        // the selection is lost.
	        Object[] SelectedDirectories = new Object[Selection.objects.Length];
	        for (int i = 0; i < Selection.objects.Length; i++)
	        {
	            SelectedDirectories[i] = Selection.objects[i];
	        }

	        if (Selection.objects.Length > 0)
	        {
	            foreach (Object obj in Selection.objects)
	            {
	                string selectionPath = AssetDatabase.GetAssetPath(obj); // <-- Relative path
	                
	                if (Directory.Exists(selectionPath))
	                {
	                    string[] DirectoryNameOnlyArray = selectionPath.Split('/');
	                    string DirectoryNameOnly = 
	                        DirectoryNameOnlyArray[DirectoryNameOnlyArray.Length - 1];

	                    // Grab the files inside this folder, and add them to the dictionary.
	                    string[] fileEntries = Directory.GetFiles(selectionPath);
	                    
	                    if (!DirAndFileDictionary.ContainsKey(DirectoryNameOnly))
	                    {
	                        DirAndFileDictionary.Add(DirectoryNameOnly, fileEntries);
	                    }
	                }
	                else
	                {
	                    string[] fileEntry = new string[] {selectionPath};
	                    if (!DirAndFileDictionary.ContainsKey(obj.name))
	                    {
	                        DirAndFileDictionary.Add(obj.name, fileEntry);
	                    }
	                }
	            }
	        }
	        else
	        {
	            Debug.Log("No Directories were selected to bundle!");
	            return;
	        }

	        int targetCounter = targets.Count;

	        // Ask if user wants to export to ALL or only the CURRENT platform.
	        bool AllPlatFormExport = EditorUtility.DisplayDialog(
	            "Target Platform(s)?",
	            "Would you like to export the selected items for ALL platforms, or " + 
	            "only CURRENT platform?",
	            "ALL",
	            "CURRENT");

	        if (!AllPlatFormExport)
	        {
	            targetCounter = 1;
	        }

	        for (int i = 0; i < targetCounter; i++)
	        {
	            Debug.Log("Exporting bundles for " + targets[i]);          
	            EditorUserBuildSettings.SwitchActiveBuildTarget(targets[i]);

	            string bundleName = "";

	            // Loop over Key Entries with foreach and export each one.
	            foreach (KeyValuePair<string, string[]> DictionaryKVP in DirAndFileDictionary)
	            {
	                bundleName = DictionaryKVP.Key;
	                string[] newStringValueArray = DictionaryKVP.Value;
	                Object[] prefabs = new Object[newStringValueArray.Length];
	                for (int x = 0; x < newStringValueArray.Length; x++)
	                {
	                    prefabs[x] = 
	                        AssetDatabase.LoadAssetAtPath(newStringValueArray[x], typeof(Object));
	                }
	                Debug.Log("Exporting bundle " + bundleName);
	                
	                string path = "";
	                path = TargetPath(targets[i]);
	                ExportCombinedBundle(prefabs, path + bundleName + ASSETBUNDLE_EXT, targets[i]);
	            }
	        }
	        // Always reset target to iOS when done
	        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTarget.iPhone);
	        
	        EditorUtility.DisplayDialog("Export complete!", "Wasn't that easy?", "OK", "");
	    }

	    static private string TargetPath(BuildTarget target)
	    {
	        string returnPath = "";
	        switch (target)
	        {
	            case BuildTarget.iPhone:
	                returnPath = selectedPath + IOS_BUNDLE_PATH;
	                break;
	            
	            case BuildTarget.Android:
	                returnPath = selectedPath + ANDROID_BUNDLE_PATH;
	                break;
	            
	            case BuildTarget.WebPlayer:
	                returnPath = selectedPath + WEBPLAYER_BUNDLE_PATH;
	                break;
	        }
	        return returnPath;
	    }

	    static private void SetExportPath()
	    {
	        int option = EditorUtility.DisplayDialogComplex(
	            "Where would you like the bundles saved?",
	            "Choose starts-art to export the bundle for an engineer to grab " +
	            "for integration. Choose starts-game-assets to test the bundle " +
	            "locally and potentially commit to production.",
	            "starts-art",
	            "Other",
	            "starts-game-assets");

	        string baseDirectory = "";

	        switch (option)
	        {
	            case 0:
	                baseDirectory = BUNDLE_PATH_ART;
	                break;
	            case 1:
	                baseDirectory = EditorUtility.OpenFolderPanel(
	                    "Select the base export directory", "", "") + "/";
	                break;
	            case 2:
	                baseDirectory = BUNDLE_PATH_GAME;
	                break;
	            default:
	                Debug.LogError("Invalid selection for export.");
	                break;
	        }

	        // Verify path exists
	        if (baseDirectory == "" || !Directory.Exists(baseDirectory))
	        {
	            throw new System.Exception("Base directory does not exist: " + baseDirectory);
	        }

	        selectedPath = baseDirectory;

	        // Create subdirectories if they do not exist
	        if (!Directory.Exists(baseDirectory + ANDROID_BUNDLE_PATH))
	        {
	            Directory.CreateDirectory(baseDirectory + ANDROID_BUNDLE_PATH);
	        }
	        if (!Directory.Exists(baseDirectory + IOS_BUNDLE_PATH))
	        {
	            Directory.CreateDirectory(baseDirectory + IOS_BUNDLE_PATH);
	        }
	        if (!Directory.Exists(baseDirectory + WEBPLAYER_BUNDLE_PATH))
	        {
	            Directory.CreateDirectory(baseDirectory + WEBPLAYER_BUNDLE_PATH);
	        }
	    }

	    static private void ExportBundle(Object prefab, string path, BuildTarget target)
	    {
	        BuildPipeline.BuildAssetBundle(
	            prefab,
	            new Object[]{prefab},
	            path,
	            BuildAssetBundleOptions.CollectDependencies |
	            BuildAssetBundleOptions.CompleteAssets,
	            target);
	    }

	    static private void ExportCombinedBundle(Object[] prefab, string path, BuildTarget target)
	    {
	        BuildPipeline.BuildAssetBundle(
	            prefab[0],
	            prefab,
	            path,
	            BuildAssetBundleOptions.CollectDependencies |
	            BuildAssetBundleOptions.CompleteAssets,
	            target);
	    }
	}
}
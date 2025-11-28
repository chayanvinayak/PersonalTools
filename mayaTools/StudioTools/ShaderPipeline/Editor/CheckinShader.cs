using UnityEngine;
using UnityEditor;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;

namespace ShaderUtils
{
	public class CheckinShader : MonoBehaviour 
	{
		// Config Section
		static string userid =  System.Security.Principal.WindowsIdentity.GetCurrent().Name;
		static string assetBundleDirectory = "/Users/" + userid + "/src/starts-game-assets/develop/assetbundles";
		static string mayaPythonPath = "/Applications/Autodesk/maya2014/Maya.app/Contents/Frameworks/Python.framework/Versions/2.7/Resources/Python.app/Contents/MacOS/Python";
		static string standalonePythonPath = "/usr/bin/python";
		static string scriptPath = "/Users/" + userid + "/src/starts-tools/AssetPipeline/Python/scripts/copyAndCheckIn.py";
		static string shaderDirectory = "/Users/" + userid + "/src/starts-tools/AssetPipeline/Unity/ShaderDev/Assets/_shaders";
		static string bundleName = "_shaders.assetbundle";
		static string installBashScript = "/Users/" + userid + "/src/starts-tools/AssetPipeline/Python/lib/installPython.sh";
		static string terminalPath = "/Applications/Utilities/Terminal.app"; 

		[MenuItem("Git-Operation/Checkin-Shaders", false, 1)]
		static public void CheckinShaders()
		{
			print (" In Progress....");
			runPython();		
		}


		static void installPython()
		{
			print (installBashScript);
			System.Diagnostics.Process.Start("/Applications/Utilities/Terminal.app/Contents/MacOS/Terminal", installBashScript );
		}

		static void runPython()
		{

			//string machineName = Environment.MachineName;
			var stringPath = "-u " + scriptPath; 
			var myProcess = new Process();
			string pythonPath = "";
			if (File.Exists (mayaPythonPath)) 
			{
				pythonPath = mayaPythonPath;
				print("Maya Python found");
            } 
			else if (File.Exists (standalonePythonPath))
			{
				pythonPath = standalonePythonPath;
				print("Standalone Python found");
			}
			else
			{
				print("Install python first");
                //installPython();
				//return;
			}

			ProcessStartInfo startInfo;
			Process process;
			string directory;
			string pyArgs;
			string script;
			
			startInfo = new ProcessStartInfo(pythonPath);
			//startInfo.WorkingDirectory = directory;
			startInfo.Arguments = scriptPath;// + " " + pyArgs;
			startInfo.UseShellExecute = false;
			startInfo.CreateNoWindow = false;
			startInfo.RedirectStandardOutput = true;
			startInfo.RedirectStandardError = true;
			
            process = new Process();
            process.StartInfo = startInfo;
            process.Start();
            
            string s;
            while ((s = process.StandardOutput.ReadLine()) != null)
			{
				print(s);
			}

		}

		static void exportBundle()
		{

			// Step1 : Find targets to export

			List<BuildTarget> targets = new List<BuildTarget>();
			targets.Add(BuildTarget.Android);
			targets.Add(BuildTarget.iPhone);
			targets.Add(BuildTarget.WebPlayer);
			
			// Ensure that the current build target is the first target in the
			// list to minimize the amount of asset re-importing that is done.
			// Whichever was used last will be used first in the subsequent export
			int targetCounter = targets.Count;

			for (int i = 0; i < targetCounter; i++)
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

			// Step2 : Get the list of all shaders in ShaderDirectory

			string[] allShaders = Directory.GetFiles(shaderDirectory);
			UnityEngine.Object[] allShadersObject = new UnityEngine.Object[allShaders.Length];

			for (int i = 0; i < allShaders.Length; i++) 
			{
				if (allShaders[i].Contains(".meta") == false)
				{
					string[] path = Regex.Split(allShaders[i], "Assets");
					// Get the shader object from the shader file path 
					allShadersObject[i] = Resources.LoadAssetAtPath("Assets"+ path[1],typeof(Shader)) ;
				}
			}

            // Step 3 : Export AssetBundles for all platforms
			for (int i = 0;  i < targetCounter; i++)
			{
				UnityEngine.Debug.Log("Exporting bundles for " + targets[i]);
				string fullPath = assetBundleDirectory;
				switch(targets[i].ToString())
				{
					case "iPhone":
						fullPath = fullPath + "/ios/" + bundleName;
						break;
					case "Android":
						fullPath = fullPath + "/android/" + bundleName;
	                    break;
					case "WebPlayer":
						fullPath = fullPath + "/webplayer/" + bundleName;
	                    break;
                    default:
						Console.WriteLine("Invalid selection. Please select 1, 2, or 3.");
						break;
                }
                
                EditorUserBuildSettings.SwitchActiveBuildTarget(targets[0]);
				ExportShaderBundle(allShadersObject, fullPath, targets[0]);
			}

		}

		static void print(string line)
		{
			UnityEngine.Debug.Log(line);
		}

		static void ExportShaderBundle(UnityEngine.Object[] stuff, string path, UnityEditor.BuildTarget target)
		{
			BuildPipeline.BuildAssetBundle(
				stuff[0],
				stuff,
				path,
				BuildAssetBundleOptions.CollectDependencies |
				BuildAssetBundleOptions.CompleteAssets,
				target);
		}
	}
}
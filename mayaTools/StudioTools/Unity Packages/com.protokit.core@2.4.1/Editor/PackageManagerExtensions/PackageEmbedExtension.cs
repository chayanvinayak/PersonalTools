// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.IO;
using System.Diagnostics;
using System.Threading.Tasks;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.PackageManager;
using UnityEditor.PackageManager.UI;
using UnityEngine.UIElements;
using PInfo = UnityEditor.PackageManager.PackageInfo;

namespace Protokit.Core.PackageExtensions {

  public class PackageEmbedExtension : IPackageManagerExtension {

    private static GUIContent ServerOption;
    private static GUIContent GitOption;
    private static GUIContent EmbeddedOption;
    private static GUIContent LocalOption;

    private static List<GUIContent> _tmpOptions = new List<GUIContent>();
    private static GUIContent[] _contentArray = new GUIContent[2];

    [InitializeOnLoadMethod]
    static void Init() {
      PackageUtility.RegisterPackageExtension(new PackageEmbedExtension(), priority: 0);
    }

    PackageEmbedExtension() {
      ServerOption = ServerOption ?? new GUIContent("Server");
      GitOption = GitOption ?? new GUIContent("Git");
      EmbeddedOption = EmbeddedOption ?? new GUIContent("Project Local");
      LocalOption = LocalOption ?? new GUIContent("Machine Local");
    }

    private PInfo _info;

    public VisualElement CreateExtensionUI() {
      return new IMGUIContainer(OnGUI);
    }

    public void OnPackageAddedOrUpdated(PInfo packageInfo) {
      _info = packageInfo;
    }

    public void OnPackageRemoved(PInfo packageInfo) {

    }

    public void OnPackageSelectionChange(PInfo packageInfo) {
      _info = packageInfo;
    }

    private void OnGUI() {
      if (_info == null) {
        return;
      }

      switch (_info.status) {
        case PackageStatus.Error:
        case PackageStatus.Unavailable:
        case PackageStatus.Unknown:
          return;
      }

      bool embedToolAvailable = false;
      switch (_info.source) {
        case PackageSource.Embedded:
        case PackageSource.Git:
        case PackageSource.Local:
        case PackageSource.Registry:
          embedToolAvailable = true;
          break;
      }

      //Don't show tool for uninstalled packages
      if (string.IsNullOrEmpty(_info.resolvedPath)) {
        embedToolAvailable = false;
      }

      if (!embedToolAvailable) {
        return;
      }

      GUIContent currentOption;

      _tmpOptions.Clear();
      _tmpOptions.Add(ServerOption);
      _tmpOptions.Add(EmbeddedOption);

      switch (_info.source) {
        case PackageSource.Embedded:
          currentOption = EmbeddedOption;
          break;
        case PackageSource.Registry:
          currentOption = ServerOption;
          break;
        case PackageSource.Local:
          _tmpOptions.Add(LocalOption);
          currentOption = LocalOption;
          break;
        case PackageSource.Git:
          _tmpOptions.Add(GitOption);
          currentOption = GitOption;
          break;
        default:
          UnityEngine.Debug.LogError("Unexpected package type: " + _info.source);
          return;
      }

      if (_contentArray.Length != _tmpOptions.Count) {
        _contentArray = new GUIContent[_tmpOptions.Count];
      }
      for (int i = 0; i < _tmpOptions.Count; i++) {
        _contentArray[i] = _tmpOptions[i];
      }

      using (new GUILayout.HorizontalScope()) {
        GUILayout.Space(3);

        GUILayout.Label(new GUIContent("Package Source: ", _info.resolvedPath), GUILayout.Width(115));

        if (_info.status == PackageStatus.InProgress) {
          GUILayout.Label("Loading...", GUILayout.ExpandWidth(false));
        } else {
          int currIndex = _tmpOptions.IndexOf(currentOption);
          int newIndex = EditorGUILayout.Popup(currIndex, _contentArray, GUILayout.Width(18));

          GUILayout.Label(currentOption, GUILayout.ExpandWidth(false));

          if (newIndex != currIndex) {
            PackageSource newSource;
            if (_contentArray[newIndex] == ServerOption) {
              newSource = PackageSource.Registry;
            } else if (_contentArray[newIndex] == GitOption) {
              newSource = PackageSource.Git;
            } else if (_contentArray[newIndex] == LocalOption) {
              newSource = PackageSource.Local;
            } else if (_contentArray[newIndex] == EmbeddedOption) {
              newSource = PackageSource.Embedded;
            } else {
              UnityEngine.Debug.LogError("Unexpected package type: " + _contentArray[newIndex].text);
              return;
            }

            SwitchPackageMode(newSource);
          }
        }
      }
    }

    private void SwitchPackageMode(PackageSource newMode) {
      if (newMode == PackageSource.Embedded) {
        EmbedPackage();
      } else if (newMode == PackageSource.Registry && _info.source == PackageSource.Embedded) {
        UnEmbedPackage();
      } else {
        UnityEngine.Debug.LogError("");
      }
    }

    private async void EmbedPackage() {
      bool shouldEmbed = EditorUtility.DisplayDialog($"Embedding {_info.name}",
                                                     $"Are you sure you want to convert {_info.displayName} to a Project Local package?\n\n" +
                                                     $"This will allow you to make any changes you want to the package, but you will not be able to get new " +
                                                     $"published updates without discarding any changes you have made.",
                                                     $"Convert Package",
                                                     $"Cancel");

      if (!shouldEmbed) {
        return;
      }

      bool success;
#if UNITY_2019_2_OR_NEWER
      success = await EmbedPackage2019_2();
#else
      success = await EmbedPackage2019_1();
#endif

      if (!success) {
        EditorUtility.DisplayDialog("Embed Error", "There was an unexpected error encountered during the embed process, check the console for more details", "Ok");
      }
    }

#if UNITY_2019_2_OR_NEWER
    private async Task<bool> EmbedPackage2019_2() {
      var embedRequest = Client.Embed(_info.name);
      while (!embedRequest.IsCompleted) {
        await Task.Delay(10);
      }

      if (embedRequest.Status == StatusCode.Failure) {
        UnityEngine.Debug.LogError(embedRequest.Error.message);
      }

      return embedRequest.Status == StatusCode.Success;
    }
#endif

    private async Task<bool> EmbedPackage2019_1() {
      string projectDir = Directory.GetParent(Application.dataPath).FullName;
      string packagesDir = Path.Combine(projectDir, "Packages");

      ProcessStartInfo startInfo = new ProcessStartInfo();
      startInfo.CreateNoWindow = true;
      startInfo.WindowStyle = ProcessWindowStyle.Hidden;
      startInfo.UseShellExecute = false;
      startInfo.RedirectStandardError = true;
      startInfo.RedirectStandardOutput = true;

      MakeAllFilesWritable(_info.resolvedPath);

      switch (Application.platform) {
        case RuntimePlatform.WindowsEditor:
          startInfo.FileName = "CMD.exe";
          startInfo.Arguments = $"/C move \"{_info.resolvedPath}\" \"{Path.Combine(packagesDir, _info.name)}\"";
          break;
        case RuntimePlatform.OSXEditor:
          startInfo.FileName = "cp";
          startInfo.Arguments = $"\"{_info.resolvedPath}\" \"{Path.Combine(packagesDir, _info.name)}\"";
          break;
      }
      var process = Process.Start(startInfo);

      bool anyError = false;
      try {
        while (true) {
          if (EditorUtility.DisplayCancelableProgressBar("Embedding Packages", "Embedding Packages...", 0.0f)) {
            process.Kill();
            break;
          }

          if (process.HasExited) {
            string output = process.StandardOutput.ReadToEnd();
            if (!string.IsNullOrEmpty(output)) {
              UnityEngine.Debug.Log(output);
            }
            string error = process.StandardError.ReadToEnd();
            if (!string.IsNullOrEmpty(error)) {
              anyError = true;
              UnityEngine.Debug.LogError(error);
            }
            break;
          }

          await Task.Delay(50);
        }
      } finally {
        EditorUtility.ClearProgressBar();
        AssetDatabase.Refresh();
      }

      return !anyError;
    }

    private void UnEmbedPackage() {
      bool shouldUnEmbed = EditorUtility.DisplayDialog($"Reverting {_info.name}",
                                                       $"Are you sure you want to convert {_info.displayName} back to a Server hosted package?\n\n" +
                                                       $"This will DISCARD any changes you have made to the package, and overwrite them with the version hosted on " +
                                                       $"the server.\n\n" +
                                                       $"THIS OPERATION CANNOT BE UNDONE.",
                                                       $"Revert {_info.name} to Server Version.",
                                                       $"Cancel");

      if (!shouldUnEmbed) {
        return;
      }

      Directory.Delete(_info.resolvedPath, recursive: true);
      AssetDatabase.Refresh();
    }

    private static void MakeAllFilesWritable(string path) {
      foreach (var file in new DirectoryInfo(path).GetFiles("*", SearchOption.AllDirectories)) {
        file.IsReadOnly = false;
      }
    }

    private enum PackageState {
      Server,
      Local
    }
  }
}

// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace Protokit.Browser {

  public static class ProtokitBrowserProjectSettings {

    private const string DISABLE_UPDATE_ON_PROJECT_LAUNCH_DEFINE = "PROTOKIT_BROWSER_DISABLE_UPDATE_ON_PROJECT_LAUNCH";

    public static bool CanUpdateOnProjectLaunch {
      get {
#if PROTOKIT_BROWSER_DISABLE_UPDATE_ON_PROJECT_LAUNCH
        return false;
#else
        return true;
#endif
      }
    }

    private static readonly GUIContent LabelContent = new GUIContent("Protokit Browser Auto-Refresh:", "Whether or " +
      "not the ProtoKit Browser should automatically refresh the package list when the project is launched.");
    private static readonly GUIContent DisabledContent = new GUIContent("DISABLED");
    private static readonly GUIContent EnabledContent = new GUIContent("ENABLED");
    private static readonly GUIContent DisableContent = new GUIContent("Disable Auto-Refresh");
    private static readonly GUIContent EnableContent = new GUIContent("Enable Auto-Refresh");

    [SettingsProvider]
    private static SettingsProvider CreateBrowserSettingsProvider() {
      return new SettingsProvider("Project/Protokit Core/Browser", SettingsScope.Project) {
        label = "Browser",
        keywords = new HashSet<string>() { "ProtoKit", "Core", "Browser" },
        guiHandler = ctx => {
          EditorGUILayout.Space();
          using (new EditorGUI.IndentLevelScope()) {

            var target = EditorUserBuildSettings.activeBuildTarget;
            var group = BuildPipeline.GetBuildTargetGroup(target);
            var defines = PlayerSettings.GetScriptingDefineSymbolsForGroup(group);
            var stripped = defines.Replace(DISABLE_UPDATE_ON_PROJECT_LAUNCH_DEFINE, "");

            bool isPresent = defines.Contains(DISABLE_UPDATE_ON_PROJECT_LAUNCH_DEFINE);

            using (new GUILayout.HorizontalScope()) {
              EditorGUILayout.LabelField(LabelContent, GUILayout.ExpandWidth(false));
              if (isPresent) {
                GUILayout.Label(DisabledContent);
              } else {
                GUILayout.Label(EnabledContent);
              }

              GUILayout.FlexibleSpace();
              if (GUILayout.Button(EnableContent)) {
                PlayerSettings.SetScriptingDefineSymbolsForGroup(group, stripped);
              }
              if (GUILayout.Button(DisableContent)) {
                PlayerSettings.SetScriptingDefineSymbolsForGroup(group, $"{stripped} {DISABLE_UPDATE_ON_PROJECT_LAUNCH_DEFINE}");
              }
            }
          }
        }
      };
    }
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

public static class UtilityPreferences {

  private const string TRANSFORM_CLEAR_UTIL_ENABLED_KEY = "Protokit_ScriptingUtilities_TransformClearUtil_Enabled";

  public static bool TransformClearUtilEnabled {
    get => EditorPrefs.GetBool(TRANSFORM_CLEAR_UTIL_ENABLED_KEY, defaultValue: true);
    set => EditorPrefs.SetBool(TRANSFORM_CLEAR_UTIL_ENABLED_KEY, value);
  }

  [SettingsProvider]
  private static SettingsProvider CreatePlayerSettingsProvider() {
    return new SettingsProvider("Preferences/Protokit/Utility", SettingsScope.User) {
      label = "Utility",
      keywords = new HashSet<string>() { "OSIG", "Tools", "Protokit", "Utility" },
      guiHandler = (ctx) => {
        EditorGUIUtility.labelWidth = 200;

        using (var check = new EditorGUI.ChangeCheckScope()) {
          bool newValue = EditorGUILayout.Toggle(new GUIContent("Enable Transform Clear Util", "This utility shows up in the header of your transform component, allowing you to reset it to the default configuration with the click of a button."), TransformClearUtilEnabled);

          if (check.changed) {
            TransformClearUtilEnabled = newValue;
          }
        }
      }
    };
  }
}
#endif

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout.Internals {
  public static class OCLayoutPreferences {
    private const string SHOW_NAMES_IN_HIERARCHY_KEY = "OsigTools_Layout_ShowTypeNamesInHierarchy";
    private const string HIERARCHY_TYPE_COLOR_KEY = "OsigTools_Layout_TypeNameColor";
    private const string HIERARCHY_OFFSET_KEY = "OsigTools_Layout_TypeNameOffset";

    private const string GIZMO_SELECTION_ENABLED_KEY = "OsigTools_Layout_GizmoSelectionEnabled";
    private const string GIZMO_SELECTION_DRAW_CHILDREN_KEY = "OsigTools_Layout_GizmoSelectionDrawsChildren";
    private const string GIZMO_SELECTION_DRAW_ATTATCH_SIZE_KEY = "OsigTools_Layout_GizmoSelectionDrawsAttatchSize";

    private const string GIZMO_SELECTION_EDGE_COLOR_KEY = "OsigTools_Layout_GizmoSelectionEdgeColor";
    private const string GIZMO_SELECTION_FILL_COLOR_KEY = "OsigTools_Layout_GizmoSelectionFillColor";
    private const string GIZMO_SELECTION_CHILD_COLOR_KEY = "OsigTools_Layout_GizmoSelectionChildColor";

    private const string GIZMO_SELECTION_ATTACH_COLOR_KEY = "OsigTools_Layout_GizmoSelectionAttachColor";

    //Handles
    private const string HANDLES_EDIT_COLOR = "OsigTools_Layout_HandlesEditColor";
    private const string HANDLES_SNAP_COLOR = "OsigTools_Layout_HandlesSnapColor";
    private const string HANDLES_NEIGHBOR_COLOR = "OsigTools_Layout_HandlesNeighborColor";
    private const string HANDLES_SIZE = "OsigTools_Layout_Handlessize";

    private const string SINGLETON_HIDE_KEY = "OsigTools_Layout_SingletonHideFromHierarchy";


    public static bool ShowTypeNamesInHierarchy {
      get => EditorPrefs.GetBool(SHOW_NAMES_IN_HIERARCHY_KEY, defaultValue: false);
      set => EditorPrefs.SetBool(SHOW_NAMES_IN_HIERARCHY_KEY, value);
    }

    public static Color HierarchyTypeNameColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(HIERARCHY_TYPE_COLOR_KEY, "#88BE7D88"), out Color value);
        return value;
      }
      set => EditorPrefs.SetString(HIERARCHY_TYPE_COLOR_KEY, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static float HierarchyTypeNameOffset {
      get => EditorPrefs.GetFloat(HIERARCHY_OFFSET_KEY, defaultValue: 0.0f);
      set => EditorPrefs.SetFloat(HIERARCHY_OFFSET_KEY, value);
    }

    public static bool SelectionGizmoEnabled {
      get => EditorPrefs.GetBool(GIZMO_SELECTION_ENABLED_KEY, defaultValue: true);
      set => EditorPrefs.SetBool(GIZMO_SELECTION_ENABLED_KEY, value);
    }

    public static bool SelectionGizmoDrawsChildren {
      get => EditorPrefs.GetBool(GIZMO_SELECTION_DRAW_CHILDREN_KEY, defaultValue: false);
      set => EditorPrefs.SetBool(GIZMO_SELECTION_DRAW_CHILDREN_KEY, value);
    }

    public static bool SelectionGizmoDrawsAttachSize {
      get => EditorPrefs.GetBool(GIZMO_SELECTION_DRAW_ATTATCH_SIZE_KEY, defaultValue: true);
      set => EditorPrefs.SetBool(GIZMO_SELECTION_DRAW_ATTATCH_SIZE_KEY, value);
    }

    public static Color SelectionGizmoEdgeColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(GIZMO_SELECTION_EDGE_COLOR_KEY, "#FFFFFF88"),
          out Color value);
        return value;
      }
      set => EditorPrefs.SetString(GIZMO_SELECTION_EDGE_COLOR_KEY, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static Color SelectionGizmoFillColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(GIZMO_SELECTION_FILL_COLOR_KEY, "#FFFFFF11"),
          out Color value);
        return value;
      }
      set => EditorPrefs.SetString(GIZMO_SELECTION_FILL_COLOR_KEY, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static Color SelectionGizmoAttachColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(GIZMO_SELECTION_ATTACH_COLOR_KEY, "#88BE7D88"),
          out Color value);
        return value;
      }
      set => EditorPrefs.SetString(GIZMO_SELECTION_ATTACH_COLOR_KEY, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static Color SelectionGizmoChildColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(GIZMO_SELECTION_CHILD_COLOR_KEY, "#FFFFFF0A"),
          out Color value);
        return value;
      }
      set => EditorPrefs.SetString(GIZMO_SELECTION_CHILD_COLOR_KEY, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    //Handles
    public static Color HandlesEditColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(HANDLES_EDIT_COLOR, "#2682C5"), out Color value);
        return value;
      }
      set => EditorPrefs.SetString(HANDLES_EDIT_COLOR, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static Color HandlesSnapColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(HANDLES_SNAP_COLOR, "#E34825"), out Color value);
        return value;
      }
      set => EditorPrefs.SetString(HANDLES_SNAP_COLOR, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static Color HandlesNeighborColor {
      get {
        ColorUtility.TryParseHtmlString(EditorPrefs.GetString(HANDLES_NEIGHBOR_COLOR, "#F5B613"), out Color value);
        return value;
      }
      set => EditorPrefs.SetString(HANDLES_NEIGHBOR_COLOR, "#" + ColorUtility.ToHtmlStringRGBA(value));
    }

    public static float HandlesSize {
      get => EditorPrefs.GetFloat(HANDLES_SIZE, defaultValue: 0.05f);
      set => EditorPrefs.SetFloat(HANDLES_SIZE, value);
    }

    public static bool HideSingletonInHierarchy {
      get => EditorPrefs.GetBool(SINGLETON_HIDE_KEY, defaultValue: true);
      set => EditorPrefs.SetBool(SINGLETON_HIDE_KEY, value);
    }

    [SettingsProvider]
    private static SettingsProvider CreatePlayerSettingsProvider() {
      return new SettingsProvider("Project/Protokit/Layout", SettingsScope.Project) {
        label = "Layout",
        keywords = new HashSet<string>() { "OSIG", "Tools", "Protokit", "Layout" },
        guiHandler = (ctx) => {
          EditorGUILayout.Space();
          EditorGUILayout.LabelField("Engine Settings", EditorStyles.boldLabel);
          ShowDefineToggle("Burst Compilation", "OSIG_LAYOUT_DISABLE_BURST");
          ShowDefineToggle("Lazy Evaluation", "OSIG_LAYOUT_DISABLE_LAZY_EVAL");
          ShowDefineToggle("Log Dirtying Actions", "OSIG_LAYOUT_ENABLE_DIRTY_LOGGING", presentIsDisabled: false);
        }
      };
    }

    [SettingsProvider]
    private static SettingsProvider CreatePreferencesSettingsProvider() {
      return new SettingsProvider("Preferences/OSIG/Layout", SettingsScope.User) {
        label = "Layout",
        keywords = new HashSet<string>() { "OSIG", "Tools", "Layout" },
        guiHandler = (ctx) => {
          EditorGUIUtility.labelWidth = 200;
          EditorGUILayout.Space();

          using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
            EditorGUILayout.LabelField("Hierarchy Type Names", EditorStyles.boldLabel);

            using (var check = new EditorGUI.ChangeCheckScope()) {
              bool newValue = EditorGUILayout.Toggle("Enable", ShowTypeNamesInHierarchy);
              if (check.changed) {
                ShowTypeNamesInHierarchy = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Name Color", HierarchyTypeNameColor);
              if (check.changed) {
                HierarchyTypeNameColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              float newValue = EditorGUILayout.FloatField("Name Offset", HierarchyTypeNameOffset);
              if (check.changed) {
                HierarchyTypeNameOffset = Mathf.Max(0, newValue);
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              bool newValue = EditorGUILayout.Toggle("Hide Singleton", HideSingletonInHierarchy);
              if (check.changed) {
                HideSingletonInHierarchy = newValue;
              }
            }
          }

          EditorGUILayout.Space();

          using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
            EditorGUILayout.LabelField("Selection Gizmos", EditorStyles.boldLabel);

            using (var check = new EditorGUI.ChangeCheckScope()) {
              bool newValue = EditorGUILayout.Toggle("Enabled", SelectionGizmoEnabled);
              if (check.changed) {
                SelectionGizmoEnabled = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              bool newValue = EditorGUILayout.Toggle("Include Children", SelectionGizmoDrawsChildren);
              if (check.changed) {
                SelectionGizmoDrawsChildren = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              bool newValue = EditorGUILayout.Toggle("Include Attach Size", SelectionGizmoDrawsAttachSize);
              if (check.changed) {
                SelectionGizmoDrawsAttachSize = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Edge Color", SelectionGizmoEdgeColor);
              if (check.changed) {
                SelectionGizmoEdgeColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Fill Color", SelectionGizmoFillColor);
              if (check.changed) {
                SelectionGizmoFillColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Attach Color", SelectionGizmoAttachColor);
              if (check.changed) {
                SelectionGizmoAttachColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Child Color", SelectionGizmoChildColor);
              if (check.changed) {
                SelectionGizmoChildColor = newValue;
              }
            }
          }

          EditorGUILayout.Space();
          EditorGUILayout.Space();

          using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
            EditorGUILayout.LabelField("Handles Gizmos", EditorStyles.boldLabel);
            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Edit Color", HandlesEditColor);
              if (check.changed) {
                HandlesEditColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Snap Color", HandlesSnapColor);
              if (check.changed) {
                HandlesSnapColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              Color newValue = EditorGUILayout.ColorField("Neighbor Color", HandlesNeighborColor);
              if (check.changed) {
                HandlesNeighborColor = newValue;
              }
            }

            using (var check = new EditorGUI.ChangeCheckScope()) {
              float newValue = EditorGUILayout.FloatField("Handle Size", HandlesSize);
              if (check.changed) {
                HandlesSize = newValue;
              }
            }
          }

          using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
            EditorGUILayout.LabelField("Custom Rect-Transform Editor", EditorStyles.boldLabel);
            ShowDefineToggle("Status", "OSIG_LAYOUT_DISABLE_CUSTOM_RECT_TRANSFORM_EDITOR");
          }
        }
      };
    }

    private static void ShowDefineToggle(string title, string define, bool presentIsDisabled = true) {
      using (new GUILayout.HorizontalScope()) {
        var target = EditorUserBuildSettings.activeBuildTarget;
        var group = BuildPipeline.GetBuildTargetGroup(target);

        string defines = PlayerSettings.GetScriptingDefineSymbolsForGroup(group);

        bool isEnabled;
        bool isPresent = defines.Contains(define);
        if (presentIsDisabled) {
          isEnabled = !isPresent;
        } else {
          isEnabled = isPresent;
        }

        string status = isEnabled ? "Enabled" : "Disabled";

        EditorGUILayout.LabelField($"{title}: {status}");

        defines = defines.Replace(define, "");

        void Insert() {
          PlayerSettings.SetScriptingDefineSymbolsForGroup(group, $"{defines} {define}");
        }

        void Remove() {
          PlayerSettings.SetScriptingDefineSymbolsForGroup(group, defines);
        }

        if (GUILayout.Button("Disable")) {
          if (presentIsDisabled) {
            Insert();
          } else {
            Remove();
          }
        }

        if (GUILayout.Button("Enable")) {
          if (presentIsDisabled) {
            Remove();
          } else {
            Insert();
          }
        }
      }
    }
  }
}
#endif

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace Protokit.Core.PrototypeDistribution {

  [CreateAssetMenu(fileName = "DistributionAsset", menuName = "Oculus/Distribution Asset", order = 1200)]
  public class DistributionAsset : ScriptableObject {

    private const string PATH_KEY_PREFIX = "PrototypingToolkit_DistributionTool_ExecutablePath_";

    [MenuItem("Protokit/Utilities/Distribution Tool")]
    private static void CreateDefaultAsset() {
      string path = "Assets/DefaultDistribution.asset";

      var asset = AssetDatabase.LoadAssetAtPath<DistributionAsset>(path);
      if (asset == null) {
        asset = CreateInstance<DistributionAsset>();
        AssetDatabase.CreateAsset(asset, path);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
      }

      Selection.activeObject = asset;
    }

    [Tooltip("The title of your prototype.  This is also used as an identifier, if you upload a new prototype of the same name, it will overwrite the older version.")]
    [SerializeField]
    private string _title = "";

    [TextArea]
    [SerializeField]
    private string _description = "";

    private string _executablePathKey {
      get {
        string path = AssetDatabase.GetAssetPath(this);
        string guid = AssetDatabase.AssetPathToGUID(path);
        return PATH_KEY_PREFIX + guid;
      }
    }

    public string Title {
      get {
        return _title;
      }
    }

    public string ExecutablePath {
      get {
        return PlayerPrefs.GetString(_executablePathKey, defaultValue: "");
      }
      set {
        PlayerPrefs.SetString(_executablePathKey, value);
      }
    }

    public string Description {
      get {
        return _description;
      }
    }

    public bool IsValidUpload {
      get {
        return !string.IsNullOrEmpty(ExecutablePath) &&
               !string.IsNullOrEmpty(Title);
      }
    }

    [CustomEditor(typeof(DistributionAsset))]
    public class DistributionAssetEditor : Editor {

      private const string PERMISSIONS_URL = "https://internalfb.com/intern/oculus/get-app/join/";
      private const string APP_LIST_URL = "https://internalfb.com/intern/oculus/get-app/list/";

      private const string TOKEN_KEY = "PrototypingToolkit_DistributionTool_Token";

      private static Dictionary<DistributionAsset, OvrProtoPush> _protoPushObjs = new Dictionary<DistributionAsset, OvrProtoPush>();

      [NonSerialized]
      private string _username;
      [NonSerialized]
      private string _password;

      private OvrProtoPush _ovrProtoPush;

      private GUIStyle _consoleOutputStyle;
      private GUIStyle _richLabelStyle;
      private GUIStyle _richWordWrappedStyle;

      private StringBuilder _consoleStringBuilder = new StringBuilder();
      private GUIContent _consoleContent = null;

      private bool HasToken {
        get {
          return EditorPrefs.HasKey(TOKEN_KEY);
        }
      }

      private string Token {
        get {
          return EditorPrefs.GetString(TOKEN_KEY, defaultValue: "");
        }
        set {
          EditorPrefs.SetString(TOKEN_KEY, value);
        }
      }

      private new DistributionAsset target {
        get {
          return (DistributionAsset)base.target;
        }
      }

      private void OnDisable() {
        if (_ovrProtoPush != null) {
          _ovrProtoPush.OnOutputLine -= OnReceivedConsoleLine;
          _ovrProtoPush.OnUploadFinished -= OnUploadFinished;
          _ovrProtoPush = null;
        }
      }

      public override void OnInspectorGUI() {
        InitStyles();

        if (_ovrProtoPush == null) {
          _protoPushObjs.TryGetValue(target, out _ovrProtoPush);

          //Instance could have been destroyed by unity, always make sure to check if it is null first
          if (_ovrProtoPush == null) {
            _ovrProtoPush = CreateInstance<OvrProtoPush>();
            _protoPushObjs[target] = _ovrProtoPush;
          }

          _ovrProtoPush.OnOutputLine += OnReceivedConsoleLine;
          _ovrProtoPush.OnUploadFinished += OnUploadFinished;

          foreach (var line in _ovrProtoPush.Lines) {
            OnReceivedConsoleLine(line);
          }
        }

        if (Event.current.type == EventType.Layout) {
          _ovrProtoPush.PumpEvents();
        }

        if (_ovrProtoPush.State == OvrProtoPush.UploadState.Uploading) {
          Repaint();
        }

        DrawInfoHeader();

        DrawConfiguration();

        DrawUploadTool();

        serializedObject.ApplyModifiedProperties();
      }

      private void InitStyles() {
        if (_consoleOutputStyle == null) {
          _consoleOutputStyle = new GUIStyle(EditorStyles.helpBox);
          _consoleOutputStyle.wordWrap = true;
          _consoleOutputStyle.richText = true;
        }

        if (_richLabelStyle == null) {
          _richLabelStyle = new GUIStyle(EditorStyles.label);
          _richLabelStyle.richText = true;
        }

        if (_richWordWrappedStyle == null) {
          _richWordWrappedStyle = new GUIStyle(EditorStyles.wordWrappedLabel);
          _richWordWrappedStyle.richText = true;
        }
      }

      #region HEADER

      private void DrawInfoHeader() {
        using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
          EditorGUILayout.LabelField("Prototype Distribution Tool", EditorStyles.largeLabel, GUILayout.Height(EditorGUIUtility.singleLineHeight * 1.5f));
          EditorGUILayout.LabelField("With this tool you can easily share prototypes with any Facebook employee. " +
                                     "The tool uploads your prototype to our distribution platform, and generates a " +
                                     "unique URL with which anyone can install your prototype on their Rift  / Quest " +
                                     "based devices with a single click.\n\n" +
                                     "To get started, click <b>Get Permissions</b>.", _richWordWrappedStyle);

          GUILayout.Space(30);

          using (new GUILayout.HorizontalScope()) {
            if (GUILayout.Button("Get Permissions", GUILayout.Height(EditorGUIUtility.singleLineHeight * 1.5f))) {
              Application.OpenURL(PERMISSIONS_URL);
            }

            if (GUILayout.Button("View Prototype Apps", GUILayout.Height(EditorGUIUtility.singleLineHeight * 1.5f))) {
              Application.OpenURL(APP_LIST_URL);
            }
          }
        }

        GUILayout.Space(25);
      }

      #endregion

      #region CONFIGURATION

      private void DrawConfiguration() {
        using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
          EditorGUILayout.LabelField("Prototype Configuration", EditorStyles.largeLabel, GUILayout.Height(EditorGUIUtility.singleLineHeight * 1.5f));

          var it = serializedObject.GetIterator();
          bool isFirst = true;
          while (it.NextVisible(isFirst)) {
            switch (it.name) {
              case "m_Script": //No need to show prototypers the script file
                break;
              case nameof(_title):
                DrawExecutablePath();
                EditorGUILayout.PropertyField(it, includeChildren: true);
                it.stringValue = it.stringValue.Trim();
                break;
              case nameof(_description):
                DrawDescription(it);
                break;
              default:
                EditorGUILayout.PropertyField(it, includeChildren: true);
                break;
            }

            isFirst = false;
          }
        }

        GUILayout.Space(25);
      }

      private void DrawExecutablePath() {
        using (new GUILayout.HorizontalScope()) {
          target.ExecutablePath = EditorGUILayout.TextField("Executable Path", target.ExecutablePath);

          var folderIcon = EditorGUIUtility.IconContent("Folder Icon");
          if (GUILayout.Button(folderIcon, GUIStyle.none, GUILayout.Height(EditorGUIUtility.singleLineHeight), GUILayout.Width(EditorGUIUtility.singleLineHeight))) {
            string directory = "";
            try {
              directory = Directory.GetParent(target.ExecutablePath).FullName;
            } catch (Exception) { }

            target.ExecutablePath = EditorUtility.OpenFilePanel("Select Executable", directory, "");

            // When uploading an exe, the entire folder is uploaded.  This is a sanity check to make sure there are no other builds present
            if (Path.GetExtension(target.ExecutablePath) == ".exe") {
              string otherBuildName = null;

              foreach (var filePath in Directory.GetFiles(Path.GetDirectoryName(target.ExecutablePath))) {
                var extension = Path.GetExtension(filePath);
                var fileName = Path.GetFileName(filePath);

                if (extension == ".apk") {
                  otherBuildName = fileName;
                  break;
                }

                if (extension == ".exe" &&
                    Path.GetFileName(filePath) != Path.GetFileName(target.ExecutablePath) &&
                    !Path.GetFileName(filePath).Contains("UnityCrashHandler")) {
                  otherBuildName = fileName;
                  break;
                }
              }

              if (otherBuildName != null) {
                EditorUtility.DisplayDialog("Additional Builds Detected", $"When uploading an executable file it must be the only build present in the folder.  Another build named '{otherBuildName}' was found.", "Ok");
                target.ExecutablePath = "";
              }
            }

            var titleProp = serializedObject.FindProperty(nameof(_title));
            if (string.IsNullOrEmpty(titleProp.stringValue)) {
              titleProp.stringValue = Path.GetFileNameWithoutExtension(target.ExecutablePath);
            }
          }
        }
      }

      private void DrawDescription(SerializedProperty prop) {
        using (new GUILayout.HorizontalScope()) {
          EditorGUILayout.PrefixLabel("Description");
          prop.stringValue = GUILayout.TextArea(prop.stringValue);
        }
      }

      #endregion

      #region UPLOAD TOOL

      private void DrawUploadTool() {
        var prevBackground = GUI.backgroundColor;

        try {
          switch (_ovrProtoPush.State) {
            case OvrProtoPush.UploadState.Success:
              GUI.backgroundColor = new Color(0.82f, 1.0f, 0.82f, 1.0f);
              break;
            case OvrProtoPush.UploadState.Error:
              GUI.backgroundColor = new Color(1.0f, 0.82f, 0.82f, 1.0f);
              break;
          }

          using (new GUILayout.VerticalScope(EditorStyles.helpBox)) {
            EditorGUILayout.LabelField("Prototype Uploading", EditorStyles.largeLabel, GUILayout.Height(EditorGUIUtility.singleLineHeight * 1.5f));
            DrawCredentials();
            DrawUploadButton();
            DrawConsoleOutput();
          }

        } finally {
          GUI.backgroundColor = prevBackground;
        }
      }

      private void DrawCredentials() {
        if (HasToken) {
          using (new EditorGUILayout.HorizontalScope()) {
            EditorGUILayout.PrefixLabel("User Token Saved");

            GUILayout.FlexibleSpace();

            if (GUILayout.Button("Copy Token")) {
              GUIUtility.systemCopyBuffer = Token;
            }

            if (GUILayout.Button("Clear Token")) {
              EditorPrefs.DeleteKey(TOKEN_KEY);
            }
          }
        } else {
          EditorGUILayout.LabelField("Enter <b>Oculus Account</b> Credentials", _richLabelStyle);
          _username = EditorGUILayout.TextField("Email", _username);
          _password = EditorGUILayout.PasswordField("Password", _password);
        }
      }

      private void DrawUploadButton() {
        var buttonHeight = GUILayout.Height(EditorGUIUtility.singleLineHeight * 2);

        //The upload button turns into a button to open the prototype URL if the upload succeeds
        if (_ovrProtoPush.Url != null && _ovrProtoPush.State == OvrProtoPush.UploadState.Success) {
          if (GUILayout.Button("Open Prototype Page", buttonHeight)) {
            Application.OpenURL(_ovrProtoPush.Url);
          }
          return;
        }

        bool canUpload = target.IsValidUpload &&
                         (HasToken || (!string.IsNullOrEmpty(_username) && !string.IsNullOrEmpty(_password)));

        using (new EditorGUI.DisabledGroupScope(_ovrProtoPush.State == OvrProtoPush.UploadState.Uploading || !canUpload)) {
          GUIContent buttonContent;
          switch (_ovrProtoPush.State) {
            case OvrProtoPush.UploadState.Uploading:
              int animFrame = Mathf.RoundToInt(Time.realtimeSinceStartup * 20) % 12;
              buttonContent = new GUIContent(EditorGUIUtility.IconContent("WaitSpin" + animFrame.ToString().PadLeft(2, '0')));
              break;
            default:
              buttonContent = new GUIContent("Upload");
              break;
          }

          if (!target.IsValidUpload) {
            buttonContent.tooltip = "A prototype needs an executable path and a title before it can be uploaded.";
          } else if (!canUpload) {
            buttonContent.tooltip = "Must enter Oculus credentials before you can upload.";
          }

          if (GUILayout.Button(buttonContent, buttonHeight)) {
            _consoleStringBuilder.Clear();
            _consoleContent = null;
            if (HasToken) {
              _ovrProtoPush.Upload(target, Token);
            } else {
              _ovrProtoPush.Upload(target, _username, _password);
            }


          }
        }
      }

      private float _inspectorWidth = 0;
      private void DrawConsoleOutput() {
        if (_consoleContent != null && _consoleContent.text.Length > 0) {
          var dummyRect = GUILayoutUtility.GetRect(0, 0);
          if (Event.current.type == EventType.Repaint) {
            _inspectorWidth = dummyRect.width;
          }

          var height = _consoleOutputStyle.CalcHeight(_consoleContent, _inspectorWidth);
          var consoleRect = GUILayoutUtility.GetRect(1, height);

          if (_ovrProtoPush.State == OvrProtoPush.UploadState.Uploading) {
            EditorGUI.LabelField(consoleRect, _consoleContent.text, _consoleOutputStyle);
          } else {
            GUI.SetNextControlName("SelectableConsole");
            EditorGUI.SelectableLabel(consoleRect, _consoleContent.text, _consoleOutputStyle);
          }
        }
      }

      private void OnReceivedConsoleLine(OvrProtoPush.ConsoleLine line) {
        if (line.IsError) {
          _consoleStringBuilder.Append("<color=#FF5555>");
        }

        _consoleStringBuilder.Append(line.Text);

        if (line.IsError) {
          _consoleStringBuilder.Append("</color>");
        }

        _consoleStringBuilder.AppendLine();

        _consoleContent = new GUIContent(_consoleStringBuilder.ToString());
      }

      private void OnUploadFinished() {
        //Forget the control if we were previously interacting with the selected panel
        //This can cause some weirdness with Unity's text selection logic
        GUI.FocusControl("");

        if (_ovrProtoPush.Token != null) {
          Token = _ovrProtoPush.Token;
        }

        if (_ovrProtoPush.IsMissingPermissions) {
          EditorUtility.DisplayDialog("User Is Missing Upload Permissions", "TODO", "Visit Permission Page");
          Application.OpenURL(PERMISSIONS_URL);
        }
      }

      #endregion
    }
  }
}

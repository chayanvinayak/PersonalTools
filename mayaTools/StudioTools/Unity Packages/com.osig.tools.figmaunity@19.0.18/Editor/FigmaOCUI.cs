namespace FigmaUnity
{
    using SimpleJSON;
    using System;
    using System.Collections.Generic;
    using System.Threading.Tasks;
    using UnityEditor;
    using UnityEditor.IMGUI.Controls;
    using UnityEngine;
    using UnityEngine.Networking;

    public static class FigmaOCUI
    {
        public static FigmaOCUILayout Layout;

        public static Transform CanvasTrans;

        public static GameObject ItkRig;

        public static Transform CenterCamera;

        public static string NodeURL;

        public static List<FigmaOCUINode> PageNodes = new List<FigmaOCUINode>();

        public static List<FigmaOCUINode> Nodes = new List<FigmaOCUINode>();

        [MenuItem("FigmaUnity/Figma OCUI Layout", false, 20)]
        public static void CreateLayout()
        {
            GameObject layoutObj = new GameObject("FigmaLayout", typeof(RectTransform), typeof(FigmaOCUILayout));
            RectTransform rectTrans = layoutObj.GetComponent<RectTransform>();
            rectTrans.sizeDelta = new Vector2(1, 1);
                
            Transform canvasTrans = FindCanvas(Selection.activeGameObject);
            layoutObj.transform.SetParent(canvasTrans);

            Selection.activeGameObject = layoutObj;

            Canvas canvasComp = canvasTrans.GetComponent<Canvas>();


            canvasTrans = DTUtils.SetCanvasNode(layoutObj.transform, canvasTrans);
            if (ItkRig == null)
            {
                ItkRig = DTUtils.InstantiateITKRig();
            }

            // TODO: Find ITKRig Objects under a parent (not in full scene)
            if (CenterCamera == null)
            {
                CenterCamera = FindChildCameraGameObject(ItkRig.transform, "CenterEye");
            }
            if (CenterCamera != null)
            {
                canvasComp.worldCamera = CenterCamera.GetComponent<Camera>();
                rectTrans.anchoredPosition = new Vector2(CenterCamera.position.x, CenterCamera.position.y);
            }

            FigmaOCUISceneManager figmaOCUISceneManager = canvasTrans.gameObject.GetComponent<FigmaOCUISceneManager>();
            if (figmaOCUISceneManager == null)
            {
                figmaOCUISceneManager = canvasTrans.gameObject.AddComponent<FigmaOCUISceneManager>();
            }

        }

        [MenuItem("FigmaUnity/Attach Animation", false, 20)]
        public static void AttachExtentionScripts()
        {
            GameObject selectedObj = Selection.activeGameObject;
            selectedObj.AddComponent<AnimationExtension>();
        }

        [MenuItem("FigmaUnity/Convert selected to Button", false, 20)]
        public static void CopyButtonComponentsOnSelected()
        {
            // This function adds component from OCButton_variant prefab that exists in "Resources" folder
            // to selected gameobject. It does not overwrite existing component i.e. only new/ non-existing
            // components are added to new object.

            GameObject OCButtonVariant = Resources.Load("OCButton_variant") as GameObject;
            GameObject selectedObj = Selection.activeGameObject;
            if (OCButtonVariant == null)
            {
                Debug.LogWarning("Can not find OCButton_variant");
                return;
            }
            if (selectedObj == null)
            {
                Debug.LogWarning("Select an object first");
                return;
            }
            Component[] components = OCButtonVariant.GetComponents(typeof(Component));

            for (var i = 0; i < components.Length; i++)
            {
                Debug.Log(components[i].name);
                System.Type componentType = components[i].GetType();
                Component sourceScript = OCButtonVariant.GetComponent(componentType);
                Component destScript = selectedObj.GetComponent(componentType);

                if (destScript == null)
                {
                    destScript = selectedObj.AddComponent(componentType);
                    // only copy component when component does not exist
                    // so that existing setting on an existing component don't
                    // get overwritten
                    EditorUtility.CopySerialized(sourceScript, destScript);
                }
            }
        }

        public static Transform FindCanvas(GameObject selectedGameObject)
        {
            ///  This function returns:
            ///   - Selected object if the selected object is a Canvas
            ///   - else return first found Canvas node in the scene
            ///   - else if no Canvas is found then it will create a gameobject with Canvas comp.

            Canvas canvas = selectedGameObject?.GetComponent<Canvas>();
            if (canvas == null)
            {
                Canvas[] canvasObjects = UnityEngine.Object.FindObjectsOfType<Canvas>();
                if (canvasObjects == null || canvasObjects.Length == 0)
                {
                    GameObject canvasObj = new GameObject("Canvas", typeof(Canvas));
                    canvas = canvasObj.GetComponent<Canvas>();
                }
                else
                {
                    canvas = canvasObjects[0];
                }

            }
            return canvas?.transform;
        }
        public static Transform FindChildCameraGameObject(Transform rootObj, string cameraName)
        {
            Camera[] cameraObjects = rootObj.GetComponentsInChildren<Camera>();
            Transform cameraObj = null;
            if (cameraName == null) {
                cameraObj = cameraObjects[0].transform;
            }
            else
            {
                for (int i = 0, count = cameraObjects.Length; i < count; i++)
                {
                    if (cameraObjects[i].name == cameraName)
                    {
                        cameraObj = cameraObjects[i].transform;
                        break;
                    }
                }

            }
            return cameraObj;

        }
    }

    [CustomEditor(typeof(FigmaOCUILayout))]
    [CanEditMultipleObjects]
    public class FigmaOCUILayoutEditor : Editor
    {
        internal SerializedProperty _prefabProp;

        internal SerializedProperty _replacementsProp;

        internal SerializedProperty _nonDestructive;

        internal SerializedProperty _useDownloadedTexture;

        internal SerializedProperty _turnOnAutoLayout;

        internal SerializedProperty _ignoreEffects;

        internal SerializedProperty _forceFlat;

        internal SerializedProperty _textureScale;

        internal SerializedProperty _nodeURL;

        internal SerializedProperty _fileId;

        internal SerializedProperty _nodeId;

        public static int SelectedNode;

        public static int SelectedPage;

        public static int SelectedFile;

        private static List<GUIContent> _fileList = null;

        private static List<GUIContent> _pages = new List<GUIContent>();

        private static List<string> _pageNames = new List<string>();

        private static List<GUIContent> _layerContent = new List<GUIContent>();

        private static string _prevNodeUrl;

        private static bool _prevLoginStatus;

        private static string _labelText = "Figma URL";

        private static bool _urlChanged;

        private static bool _guiState;

        private List<TreeViewItem> _treeViewItems = new List<TreeViewItem>() { new TreeViewItem { id = 0, depth = -1, displayName = "Nodes" } };

        private TreeViewState _nodeTreeViewState = new TreeViewState();

        private Rect _popupRect;

        private Task<bool> _taskBool;

        private Color _green = new Color(0.5f, 1, 0.5f);
        private Color _red = new Color(1, 0.5f, 0.5f);

        private void OnEnable()
        {
            FigmaOCUI.Layout = target as FigmaOCUILayout;
            _fileId = serializedObject.FindProperty("FileId");
            _nodeId = serializedObject.FindProperty("NodeId");
            _nodeURL = serializedObject.FindProperty("NodeURL");
            _prefabProp = serializedObject.FindProperty("FigmaPrefab");
            _replacementsProp = serializedObject.FindProperty("Replacements");
            _nonDestructive = serializedObject.FindProperty("NonDestructive");
            _useDownloadedTexture = serializedObject.FindProperty("UseDownloadedTexture");
            _forceFlat = serializedObject.FindProperty("ForceFlat");
            _textureScale = serializedObject.FindProperty("TextureScale");
            _turnOnAutoLayout = serializedObject.FindProperty("TurnOnAutoLayout");
            _ignoreEffects = serializedObject.FindProperty("IgnoreEffects");

            if (FigmaOCUICore.CurrentFigmaSettings == null)
            {
                FigmaOCUICore.CurrentFigmaSettings = new FigmaSettings();
            }
            UpdateCurrentSettings(serializedObject);
            CheckLogin(figmaToken: FigmaOCUICore.Token, populateNodes: true);

        }


        public override void OnInspectorGUI()
        {
            serializedObject.Update();
            GUILayout.Space(4);
            GUI.backgroundColor = new Color(1, 1, 1);

            // Use IMGUI to display UI:
            Color defaultColor = GUI.backgroundColor;
            string _figmaToken = FigmaOCUICore.Token;

            using (new GUILayout.HorizontalScope())
            {
                GUILayout.Space(1);
                if (FigmaOCUICore.Status != String.Empty)
                {
                    LoadingSpinnerOnGUI();
                }
                GUILayout.Space(1);
                EditorGUILayout.LabelField(FigmaOCUICore.Status);
                GUILayout.FlexibleSpace();
                GUILayout.Space(20);
            }

            GUILayout.Space(10);
            GUI.backgroundColor = FigmaOCUICore.IsLoggedIn ? _green : _red;
            if (!FigmaOCUICore.IsLoggedIn)
            {
                EditorGUI.BeginChangeCheck();
                _figmaToken = String.Empty;
                _figmaToken = EditorGUILayout.TextField("Figma Token", _figmaToken, GUILayout.Height(50));
                if (EditorGUI.EndChangeCheck())
                {
                    CheckLogin(figmaToken: _figmaToken, updateStoredToken: true);
                }
                using (new GUILayout.HorizontalScope())
                {
                    if (GUILayout.Button(GUIContent.none, FigmaUnityStyles.Refresh, GUILayout.Width(18)))
                    {
                        CheckLogin(figmaToken: _figmaToken, updateStoredToken: true);
                    }
                    if (GUILayout.Button("Authenticate", GUILayout.Width(90)))
                    {
                        Application.OpenURL("https://www.figma.com/oauth?client_id=vw1rmA4cyryWGVTBxMmUvj&redirect_uri=https://pages.ghe.oculus-rep.com/design/FigmaUnity/appAuth/movr_callback&scope=file_read&state=0001&response_type=code");
                        //Application.OpenURL("https://figma.com/settings");
                    }
                }
            }
            else
            {
                EditorGUILayout.Separator();
                using (new GUILayout.HorizontalScope())
                {
                    GUILayout.TextField(FigmaOCUICore.IsLoggedIn ? "Logged-in" + " : " + FigmaOCUICore.User_name : "Invalid Token");
                    if (FigmaOCUICore.IsLoggedIn)
                    {
                        GUI.backgroundColor = _red;
                        if (GUILayout.Button(new GUIContent("x", "Log-out"), GUILayout.Width(20)))
                        {
                            FigmaOCUICore.IsLoggedIn = false;
                            FigmaOCUICore.Token = String.Empty;
                            _figmaToken = String.Empty;
                            serializedObject.ApplyModifiedProperties();
                        }
                        GUI.backgroundColor = defaultColor;
                        
                    }
                }
                GUI.backgroundColor = defaultColor;
                EditorGUILayout.Separator();

                using (new GUILayout.VerticalScope(EditorStyles.helpBox))
                {
                    using (new GUILayout.HorizontalScope())
                    {
                        EditorGUILayout.PrefixLabel(_labelText);
                        EditorStyles.textField.wordWrap = true;
                        EditorGUI.BeginChangeCheck();
                        _nodeURL.stringValue = EditorGUILayout.TextArea(_nodeURL.stringValue, GUILayout.Height(50));
                        if (EditorGUI.EndChangeCheck())
                        {
                            if (_prevNodeUrl != _nodeURL.stringValue)
                            {
                                _urlChanged = true;
                                SelectedNode = 0;
                            }
                        }

                        if (_urlChanged == true)
                        {
                            if (!String.IsNullOrEmpty(_nodeURL.stringValue))
                            {
                                // Read Figma nodes when URL changes or when URL is not null but FigmaOCUI.Nodes are 0
                                (_fileId.stringValue, _nodeId.stringValue) = FileAndNodeIdFromURL(_nodeURL.stringValue);
                                _taskBool = AsyncLoadFile();
                                _urlChanged = false;
                                _prevNodeUrl = _nodeURL.stringValue;
                            }
                            else
                            {
                                _treeViewItems = null;
                                _nodeTreeViewState = null;
                                FigmaOCUICore.Status = String.Empty;
                            }
                        }
                    }
                    if (_nodeURL.stringValue != null && _treeViewItems != null && _treeViewItems.Count != 1)
                    {
                        _guiState = true;
                    }
                    else
                    {
                        _guiState = false;
                    }

                    using (new GUILayout.HorizontalScope())
                    {
                        GUI.enabled = true;
                        if (GUILayout.Button(GUIContent.none, FigmaUnityStyles.Refresh, GUILayout.Width(18)))
                        {
                            if (!String.IsNullOrEmpty(_nodeURL.stringValue))
                            {
                                (_fileId.stringValue, _nodeId.stringValue) = FileAndNodeIdFromURL(_nodeURL.stringValue);
                                _taskBool = AsyncLoadFile();
                                SelectedNode = 0;
                                _urlChanged = false;
                                _prevNodeUrl = _nodeURL.stringValue;
                            }
                            else
                            {
                                Debug.Log("Enter Figma URL and select node");
                            }
                        }
                        GUI.enabled = _guiState;

                        if (_treeViewItems != null && SelectedNode >= 0 && _treeViewItems.Count > SelectedNode && GUILayout.Button(_treeViewItems[SelectedNode]?.displayName, EditorStyles.popup))
                        {
                            if (_nodeURL.stringValue != null && _treeViewItems != null && _treeViewItems.Count != 1 && _treeViewItems[SelectedNode] != null && _treeViewItems[SelectedNode].displayName != null)
                            {
                                if (_popupRect == null || Event.current.type == EventType.Repaint || Event.current.type == EventType.Used)
                                {
                                    _popupRect = GUILayoutUtility.GetLastRect();
                                }

                                FillAndShowPopup(_treeViewItems, _nodeTreeViewState);
                            }
                        }

                        
                        
                    }
                    if (SelectedNode > 0)
                    {
                        if (GUILayout.Button("Sync URL", EditorStyles.miniButtonLeft))
                        {
                            if (_nodeURL.stringValue != null && _treeViewItems != null && _treeViewItems.Count != 1 && _treeViewItems[SelectedNode] != null && _treeViewItems[SelectedNode].displayName != null)
                            {
                                AsyncURL();
                            }
                        }
                    }

                }
                EditorGUILayout.LabelField("--", GUI.skin.horizontalSlider);

                    // update slider by 0.5 steps
                    float decimalDigits = _textureScale.floatValue % 1f;
                    // if slider goes in the decimal range of 0.35 to 0.65, 0.5 value is set 
                    // This behaves like snapping the slider of 0.5 and 0.0
                    decimalDigits = decimalDigits <= 0.65 && decimalDigits >= 0.35 ? 0.5f : decimalDigits < 0.35f ? 0f : 1f;
                    _textureScale.floatValue = ((int) _textureScale.floatValue) + decimalDigits;

                    EditorGUILayout.Slider( _textureScale , 1, 4);

                    EditorGUILayout.PropertyField(_useDownloadedTexture, new GUIContent("Use downloaded Textures", "If you want to get latest texture changes, un-check it\n" +
                                                                        "If checked, downloaded/existing textures will be attached to the gameobjects."), GUILayout.MinWidth(500));

                    EditorGUILayout.PropertyField(_forceFlat, new GUIContent("Flatten selected node", "Turn on this option if you sync selected node as flat image"), GUILayout.MinWidth(500));

                    EditorGUILayout.PropertyField(_turnOnAutoLayout, new GUIContent("Turn On Layout Stack", "If you want to use layout stack component.\n" +
                                                                        "Few objects might not come correctly as there are few difference between layout stack component of Unity and Autolayout of Figma."), GUILayout.MinWidth(500));
                Debug.Log(_turnOnAutoLayout.boolValue);
                    EditorGUILayout.PropertyField(_ignoreEffects, new GUIContent("Ignore Effects", "If effects are not ignored then any layer that has effects will come as an image"), GUILayout.MinWidth(500));


                EditorGUILayout.Separator();
                //EditorGUILayout.LabelField("--", GUI.skin.horizontalSlider);
                string texture_path = String.Empty;
                DTUtils.FIGMAUNITY_TEXTURE_DIR = EditorGUILayout.TextField("Global Texture Path", DTUtils.FIGMAUNITY_TEXTURE_DIR);

                EditorGUILayout.Separator();
                EditorGUILayout.LabelField("--", GUI.skin.horizontalSlider);
            }
            
            if (serializedObject.hasModifiedProperties)
            {
                EditorUtility.SetDirty(this);
                UpdateCurrentSettings(serializedObject);
                serializedObject.ApplyModifiedProperties();
            }
        }

        public void FillAndShowPopup(List<TreeViewItem> treeViewItems, TreeViewState nodeTreeViewState)
        {
            if (nodeTreeViewState == null)
            {
                nodeTreeViewState = new TreeViewState();
            }
            FigmaNodesPopup popup = new FigmaNodesPopup(treeViewItems, nodeTreeViewState, "Figma Nodes") ;
            popup.TreeSelectionChanged += ids =>
            {
                if (ids == null || ids.Count <= 0) return;
                SelectedNode = ids[0] + 1;
                serializedObject.ApplyModifiedProperties();
            };
            popup.TreeDoubleClickedItem += i =>
            {
                SelectedNode = i + 1;
                serializedObject.ApplyModifiedProperties();
            };
            try
            {
                PopupWindow.Show(_popupRect, popup);
            }

            catch (Exception e)
            {
                Console.WriteLine("{0} Exception.", e);
            }
        }

        public static void LoadingSpinnerOnGUI()
        {
            int frame = (int)(Time.realtimeSinceStartup * 15 % 12);
            var spinContent = EditorGUIUtility.IconContent($"d_WaitSpin{frame.ToString().PadLeft(2, '0')}");
            GUILayout.Box(spinContent, GUIStyle.none);
        }

        public async void CheckLogin(string figmaToken, bool populateNodes = false, bool updateStoredToken = false)
        {
            if (!FigmaOCUICore.IsLoggedIn)
            {
                if (!String.IsNullOrEmpty(figmaToken))
                {
                    FigmaOCUICore.Status = "Logging in...";
                    FigmaOCUICore.IsLoggedIn = await FigmaOCUICore.IsAuthenticated(figmaToken);
                    FigmaOCUICore.Status = String.Empty;
                }
            }

            if (_prevLoginStatus != FigmaOCUICore.IsLoggedIn)
            {
                _prevLoginStatus = FigmaOCUICore.IsLoggedIn;
                _nodeURL.stringValue = String.Empty;
            }

            if (FigmaOCUICore.IsLoggedIn && populateNodes)
            {
                (_treeViewItems, _layerContent) = PopulateChildNodes(_fileId.stringValue, _nodeId.stringValue);
            }
            if (FigmaOCUICore.IsLoggedIn && updateStoredToken)
            {
                FigmaOCUICore.Token = figmaToken;
            }
            //FigmaOCUICore.IsLoggedIn = await FigmaOCUICore.IsAuthenticated(figmaToken);
            GUI.backgroundColor = FigmaOCUICore.IsLoggedIn ? _green : _red;
            GUI.enabled = FigmaOCUICore.IsLoggedIn;

        }
        public void UpdateCurrentSettings(SerializedObject serializedObject)
        {
            FigmaOCUICore.CurrentFigmaSettings.nonDestructive = serializedObject.FindProperty("NonDestructive").boolValue;
            FigmaOCUICore.CurrentFigmaSettings.useDownloadedTexture = serializedObject.FindProperty("UseDownloadedTexture").boolValue;
            FigmaOCUICore.CurrentFigmaSettings.forceFlat = serializedObject.FindProperty("ForceFlat").boolValue;
            FigmaOCUICore.CurrentFigmaSettings.turnOnAutoLayout = serializedObject.FindProperty("TurnOnAutoLayout").boolValue;
            FigmaOCUICore.CurrentFigmaSettings.ignoreEffects = serializedObject.FindProperty("IgnoreEffects").boolValue;
            FigmaOCUICore.CurrentFigmaSettings.textureScale = serializedObject.FindProperty("TextureScale").floatValue;
        }
        public async Task<bool> AsyncLoadFile()
        {
            FigmaOCUICore.Status = "Loading Figma File";
            FigmaOCUI.Nodes = await LoadFile(sync: false, fileId: _fileId.stringValue, nodeId: _nodeId.stringValue, nodeLevel: 3);
            if (FigmaOCUI.Nodes.Count == 0)
            {
                FigmaOCUICore.Status = "Error : Press Refresh button";
            }
            (_treeViewItems, _layerContent) = PopulateChildNodes(_fileId.stringValue, _nodeId.stringValue);
            FigmaOCUICore.Status = String.Empty;
            return true;
        }

        public async void AsyncURL()
        {
            await SyncURL();
        }

        public (List<TreeViewItem>, List<GUIContent>) PopulateChildNodes(string fileId, string nodeId)
        {
            var treeId = 0;
            List<TreeViewItem> treeViewItems = new List<TreeViewItem>() { new TreeViewItem { id = treeId, depth = -1, displayName = "Nodes" } };
            List<GUIContent> layerContent = new List<GUIContent>();
            layerContent.Add(new GUIContent("Nodes"));

            if (!String.IsNullOrEmpty(fileId) && !String.IsNullOrEmpty(nodeId))
            {
                if (FigmaOCUI.Nodes.Count > 0)
                {
                    foreach (var node in FigmaOCUI.Nodes)
                    {
                        string name = node.Name;
                        if (!String.IsNullOrWhiteSpace(name))
                        {
                            //todo figure out why node.level/2-3 is the correct depth mapping
                            treeViewItems.Add(new TreeViewItem(treeId++, (node.Level / 2) - 3, node.Name.TrimStart()));
                            layerContent.Add(new GUIContent(node.Name));
                        }
                    }
                }
            }
            return (treeViewItems, layerContent);
        }

        public (string, string) FileAndNodeIdFromURL(string url)
        {
            string fileId = null;
            string nodeId = null;
            string fileIdSplitStr = "/file/";
            string nodeIdSplitStr = "node-id=";

            if (url.Contains(fileIdSplitStr))
            {
                url = url.Split(new string[] { fileIdSplitStr }, StringSplitOptions.None)[1];
                if (url.Contains("/"))
                {
                    fileId = url.Split('/')[0];
                    if (url.Contains(nodeIdSplitStr))
                    {
                        url = url.Split(new string[] { nodeIdSplitStr }, StringSplitOptions.None)[1];
                        if (url.Contains("/"))
                        {
                            url = url.Split('/')[0];
                        }
                        nodeId = url;
                    }
                }
            }
            return (fileId, nodeId);
        }

        public async Task<string> SyncURL()
        {
            if (SelectedNode > 0)
            {
                _nodeId.stringValue = FigmaOCUI.Nodes[SelectedNode - 1].Id;
            }
            else
            {
                Debug.LogError("Nothing to Sync");
                return null;
            }
            return await FigmaOCUICore.SyncNode(FigmaOCUICore.Token,
                                _fileId.stringValue, _nodeId.stringValue,
                                FigmaOCUI.Layout.transform, FigmaOCUICore.CurrentFigmaSettings);
        }

        public async Task<string> SyncFile()
        {
            if (FigmaOCUI.Layout.FileId == "-" || FigmaOCUI.Layout.NodeId == "-")
            {
                return null;
            }
            FigmaOCUICore.Syncing = Status.Running;

            Repaint();
            //await Task.Delay(10);
            //string fileRef = FigmaUnitySettings.FilePathList[FigmaOCUILayoutEditor.SelectedFile];
            // Debug.Log("Token: " + FigmaSettings.Instance().Token);
            // Debug.Log("FileId: " + FigmaOCUI.Layout.FileId);
            // Debug.Log("FileRef: " + fileRef);
            // Debug.Log("NodeId: " + FigmaOCUI.Layout.NodeId);
            string result = await FigmaOCUICore.SyncNode(FigmaOCUICore.Token,
                                            FigmaOCUI.Layout.FileId, FigmaOCUI.Layout.NodeId,
                                            FigmaOCUI.Layout.transform, FigmaOCUICore.CurrentFigmaSettings);
            FigmaOCUICore.Syncing = Status.Finished;
            return result;
        }

        public static async Task<KeyValuePair<bool, JSONNode>> Request(string url, string token)
        {
            UnityWebRequest request = UnityWebRequest.Get(url);
            request.SetRequestHeader("Content-Type", "application/json");
            request.SetRequestHeader("Authorization", "Bearer " + token);
            request.SendWebRequest();

            KeyValuePair<bool, JSONNode> results;

            while (!request.isDone)
            {
                await Task.Delay(10);
            }

            if (request.result == UnityWebRequest.Result.ConnectionError)
            {
                results = new KeyValuePair<bool, JSONNode>(false, request.error);
            }
            else
            {
                var N = JSON.Parse(request.downloadHandler.text);
                if (request.downloadHandler.text.StartsWith("<!DOCTYPE html>") || string.IsNullOrEmpty(request.downloadHandler.text))
                {
                    results = new KeyValuePair<bool, JSONNode>(false, "Invalid Figma Settings");
                }
                else if (N.HasKey("err") && !N["err"].IsNull)
                {
                    results = new KeyValuePair<bool, JSONNode>(false, N["err"]);
                }
                else
                {
                    results = new KeyValuePair<bool, JSONNode>(true, N);
                }
            }
            return results;
        }

        public async Task<List<FigmaOCUINode>> LoadFile(bool sync = false, string fileId = null, string nodeId = null, int depth = 0, int nodeLevel = 0)
        {
            List<FigmaOCUINode> nodes = new List<FigmaOCUINode>();
            string url = "https://api.figma.com/v1/files/" + fileId;
            if (nodeId != null)
            {
                url += "/nodes?ids=" + nodeId;
            }
            if (depth > 0)
            {
                url += "?depth=" + (depth).ToString();
            }

            float startTime = Time.time;
            KeyValuePair<bool, JSONNode> results = await FigmaOCUICore.WebRequest(FigmaOCUICore.Token, url, 0);
            float endTime = Time.time;
            //Debug.Log("File Sync Completed in " + (endTime - startTime).ToString() + "secs");
            if (results.Key)
            {
                JSONNode node = results.Value;
                FigmaOCUI.Layout.LatestVersion = node["version"];
                nodes = LoadNodes("", node, nodeLevel);
                Repaint();
            }
            return nodes;
        }

        public static List<FigmaOCUINode> LoadNodes(string path, JSONNode node, int level)
        {
            string newPath = path;
            List<FigmaOCUINode> nodes = new List<FigmaOCUINode>();

            if (node.HasKey("type") && !String.IsNullOrEmpty(node["name"]))
            {
                var t = node["type"];
                string nodeName = node["name"].Value.Replace("/", "-");

                if (level == 0)
                {
                    FigmaOCUICore.CurrentPageName = "";
                }
                else if (level == 1 && FigmaOCUICore.CurrentPageName != nodeName)
                {
                    FigmaOCUICore.CurrentPageName = nodeName;
                }

                if (level == 2)
                {
                    nodeName = "•" + new string(' ', level * 2) + " " + nodeName;
                }
                else
                {
                    nodeName = " " + new string(' ', level * 2) + " " + nodeName;
                }

                FigmaOCUINode n = new FigmaOCUINode()
                {
                    Name = nodeName,
                    Id = node["id"],
                    Data = node.ToString(),
                    Level = level,
                    PageName = FigmaOCUICore.CurrentPageName
                };

                newPath = n.Name;
                nodes.Add(n);
            }

            foreach (var n in node)
            {
                List<FigmaOCUINode> inner_nodes = LoadNodes(newPath, n, level + 1);
                foreach (var item in inner_nodes)
                {
                    nodes.Add(item);
                }
            }

            return nodes;
        }

        public RectTransform GetPrefab(string name)
        {
            for (int i = 0; i < FigmaOCUI.Layout.Replacements.Count; i++)
            {
                if (name == FigmaOCUI.Layout.Replacements[i].Text)
                    return FigmaOCUI.Layout.Replacements[i].ReplacementPrefab;
            }
            return FigmaOCUI.Layout.FigmaPrefab;
        }

        public static string FigmaFileIdFromPath(string figmaFilePath)
        {
            string splitStr = "/file/";

            if (figmaFilePath.Contains(splitStr))
            {
                figmaFilePath = figmaFilePath.Split(new string[] { splitStr }, StringSplitOptions.None)[1];
                if (figmaFilePath.Contains("/"))
                {
                    figmaFilePath = figmaFilePath.Split('/')[0];
                }
            }

            return figmaFilePath;
        }


    }
}

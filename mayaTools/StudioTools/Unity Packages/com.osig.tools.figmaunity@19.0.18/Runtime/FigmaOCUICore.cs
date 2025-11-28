using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

using SimpleJSON;
using TMPro;
using UnityEngine;
using UnityEngine.Networking;

using UnityEngine.UI;
#if OCUI
using OSIG.Tools.Layout;
using OSIG.Tools.Layout.Internals;
using OSIG.Tools.Units;
using SM = OSIG.Tools.StateMachines;
using ProtoKitUI;
#endif

#if UNITY_EDITOR
using UnityEditor;
#endif

namespace FigmaUnity
{
    public static class FigmaUnitySettings
    {
        //public static string Token;
        //const string figmaUnitySettingsPath = "Assets/Resources/FigmaUnitySettings.asset";

        public const string FIGMA_UNITY_TOKEN = "FigmaUnity_Token";
        public const string FIGMA_FILE_PATHS = "FigmaUnity_FigmaFilePaths";
        public const string FIGMA_FILE_NAMES = "FigmaUnity_FigmaFileNames";


    }
    public class FigmaOCUINode
    {
        public string Name;
        public string Id;
        public string Data;
        public int Level;
        public string PageName;
    }


    public class FigmaSettings
    {
        // This struct is to pass parameters to different functions
        // so that long list of parameters is not passed to the functions.
        public bool nonDestructive;
        public bool useDownloadedTexture;
        public bool forceFlat;
        public bool turnOnAutoLayout;
        public bool ignoreEffects;
        public float textureScale;
    }

    public enum StateNodeType
    {
        Button,
        Toggle
    }

    public enum StateType
    {
        Normal,
        Hover,
        Click,
        Active,
        Disable,
        On,
        Off,
        Other
    }

    public struct StateAndGameObject
    {
        GameObject normalStateGameObj;
        GameObject hoverStateGameObj;
        GameObject clickStateGameObj;
        GameObject activeStateGameObj;
        List<GameObject> otherStateGameObjs;
    }

    public class StateNodeInfo
    {
        public string NodeId;
        public JSONNode Node;
        public int Level;
        public StateType StateType;
        public GameObject GameObj;
        public JSONNode BaseNode;
        public GameObject BaseGameObj;
        public StateNodeType StateNodeType;
    }

    public class StateBaseNodeInfo
    {
        public GameObject gameObj;
        public JSONNode node;
        public StateNodeType stateNodeType;
    }

    public enum Status
    {
        NotStarted,
        Running,
        Finished
    }

    public enum ScrollMode
    {
        NoScroll,
        TopToBottom,
        LeftToRight,
        BottomToTop,
        RightToLeft
    }

    public static class FigmaOCUICore
    {
        private static Vector3 newPos = new Vector3(0, 0, 0);
        private static string figmaAPICallSuffix = "&geometry=paths&plugin_data=shared";
        /*
        StateNodes is a collection of nodeIds of all nodes that are the part of stateTree
        i.e any node that is either NormalState HoverState, ClickState, ReleaseState.
        */
        public static Dictionary<string, JSONNode> StateNodes = new Dictionary<string, JSONNode>();

        public static Dictionary<string, StateNodeInfo> StateNodeInfoDict = new Dictionary<string, StateNodeInfo>();
        /* 
        StateBaseNodeInfoAndGameObj: Dictionary of nodeId, GameObjects & StateNodeType
        eg: 
         ------------------------------------------------------------------
        | 046:2  |  [nodeName_gameObject , JSONNode, StateNodeType.Button] |
        |----------------------------------------------------------------- |
        | 048    |  [nodeName_gameObject , JSONNode, StateNodeType.Toggle] |
        |------------------------------------------------------------------|

        This helps to identify the gameObject of baseNodes and what type of baseNode it is (button,toggle etc) so that we can access their StateMachine component.
        */
        public static Dictionary<string, StateBaseNodeInfo> StateBaseNodeInfoAndGameObj = new Dictionary<string, StateBaseNodeInfo>();


        public static Transform CanvasTrans;
        public static Canvas CanvasComp;

        public static string User_email = String.Empty;
        public static string User_name = String.Empty;
        public static bool IsLoggedIn;



        public static List<string> ListNodeTypes = new List<string> { "CANVAS", "FRAME" /*, "GROUP"*/ , "COMPONENT", "INSTANCE", "SLICE" };
        public static List<string> Keywords = new List<string> { "-flat" };
        public static Status Syncing;
        public static string Status = String.Empty;
        public static FigmaOCUIBuildData FUBuildData = Resources.Load("FigmaOCUIBuildData") as FigmaOCUIBuildData;
        public static string NODEIDTREECONNECTOR = "->";

        public const String DEFAULT_STATE_NAME = "default";
        public const String NORMAL_STATE_NAME = "normal";
        public const String HOVER_STATE_NAME = "hover";
        public const String PRESS_STATE_NAME = "press";
        public const String CLICK_STATE_NAME = "click";
        public const String ACTIVE_STATE_NAME = "active";
        public const String BUTTON_NAME = "button";
        public const String ONOFF_NAME = "onoff";
        public const String DISABLE_STATE_NAME = "disable";

        public const String ON_STATE_NAME = "on";
        public const String OFF_STATE_NAME = "off";

        // These plugin variables should match with the Figma plugin (code.ts) variables.
        private const String PLUGIN_INTERACTIVE_GROUP_NAME = "interactiveGroupName";
        private const String PLUGIN_FU_VERSION = "version";
        private const String PLUGIN_SCROLL_MODE = "scrollMode";
        private const String PLUGIN_OSIG_FU = "OSIGFigmaUnity";
        public enum FigmaNodeType
        {
            MaskedGroup,
            Mask,
            Text,
            Image,
            Color,
            Transform,
            UnKnown
        }
        public enum StackDirection
        {
            None,
            Horizontal,
            Vertical
        }
        public enum StackXAlignment
        {
            None,
            Left,
            Center,
            Right
        }
        public enum StackYAlignment
        {
            None,
            Top,
            Center,
            Bottom
        }

        public static string CurrentPageName = "";
        public static FigmaSettings CurrentFigmaSettings;

#if OCUI
        public static Dictionary<string, KeyValuePair<ProtokitUIPanel, FigmaIndex>> ImageMap;
        public static ScriptableObject button_stateMachine_def = null;
        public static ScriptableObject toggle_stateMachine_def = null;
        public static GameObject itk_button_ColliderObj = null;
        public static GameObject itk_toggle_ColliderObj = null;
#else
        public static Dictionary<string, KeyValuePair<RawImage, FigmaIndex>> ImageMap;
#endif

        public static async Task<KeyValuePair<bool, JSONNode>> WebRequest(string token, string url, int retryNum, string postJsonStr = null)
        {
            /*   Token    - authentication token for auth0
             *   url      - url to call
             *   retryNum - number of retries if url calling fails
             *   post - json string to POST, if post is null then it is a GET Url call
             * 
             */

            KeyValuePair<bool, JSONNode> results = default;
            if (String.IsNullOrEmpty(url))
            {
                return results;
            }

            UnityWebRequest request;
            if (postJsonStr == null)
            {
                request = UnityWebRequest.Get(url);
            }
            else
            {
                request = UnityWebRequest.Post(url, postJsonStr);
            }

            request.SetRequestHeader("Content-Type", "application/json");
            //request.SetRequestHeader("Authorization", "Bearer " + token);
            //request.SetRequestHeader("User-agent", "FigmaOCUI");
            if (token != null)
            {
                //request.SetRequestHeader("X-Figma-Token", token);
                request.SetRequestHeader("Authorization", "Bearer " + token);
            }
            request.SendWebRequest();



            while (!request.isDone)
            {
                await Task.Delay(10);
            }
            if (request.isDone != true || request.result == UnityWebRequest.Result.ConnectionError || request.error != null)
            {
                Debug.LogError("Error: " + request.error + " - Figma or Internet is possibly down - " + url);
                results = new KeyValuePair<bool, JSONNode>(false, request.error);
            }
            else
            {
                var N = JSON.Parse(request.downloadHandler.text);
                if (request.downloadHandler.text.StartsWith("<!DOCTYPE html>") || string.IsNullOrEmpty(request.downloadHandler.text))
                {
                    results = new KeyValuePair<bool, JSONNode>(false, "Invalid Figma Settings");
                }
                else if (request.downloadHandler.text.Contains("<TITLE>ERROR>"))
                {
                    string errText = request.downloadHandler.text;
                    Debug.Log(errText.Split(new string[] { "TITLE" }, StringSplitOptions.None));

                    results = new KeyValuePair<bool, JSONNode>(false, "Error");
                }
                else if (N.HasKey("err") && !N["err"].IsNull)
                {
                    if (N["err"].ToString().Contains("Rate limit exceeded"))
                    {
                        if (retryNum < 5)
                        {
                            results = await WebRequest(token, url, retryNum + 1);
                        }
                        results = new KeyValuePair<bool, JSONNode>(false, N["err"]);
                        Debug.LogError("Error: " + N["err"]);
                    }
                    else
                    {
                        results = new KeyValuePair<bool, JSONNode>(false, N["err"]);
                        //Debug.LogError("Error: " + N["err"]);
                    }
                }
                else
                {
                    results = new KeyValuePair<bool, JSONNode>(true, N);
                }
            }
            return results;
        }

        public static async Task<bool> SyncImageMap(string token, string fileId, Dictionary<string, KeyValuePair<ProtokitUIPanel, FigmaIndex>> imageMap, bool useDownloadedTexture = false, float textureScale = 1.0f)
        {

            string url = "https://api.figma.com/v1/images/" + fileId + "?ids=";

            if (imageMap.Count > 0)
            {
                // Collect all the nodes for which images will be downloaded
                foreach (var item in imageMap)
                {
                    string nodeId = item.Key;
                    url += nodeId + ",";
                }

                url = url.TrimEnd(',');

                if (textureScale > 1f)
                {
                    url += "&scale=" + textureScale;
                }

                // request JSONNode of all image node in one call
                Status = "Requesting Images from Figma";
                KeyValuePair<bool, JSONNode> results = await WebRequest(token, url, 0);

                if (results.Key)
                {
                    JSONNode node = results.Value;
                    var images = node["images"];
                    foreach (var image in images)
                    {
                        string nodeId = image.Key;
                        string awsImageURL = image.Value;
                        Status = "Downloading Images from Figma";
                        await SaveImage(fileId, nodeId, awsImageURL, ImageMap[nodeId].Key, ImageMap[nodeId].Value, useDownloadedTexture);
                    }
                }
            }
            Status = String.Empty;
            return true;
        }

        public static async Task<bool> SyncImage<T>(string token, string fileId, string nodeId, Texture2D texture, float textureScale, bool useDownloaded, FigmaIndex figmaIndex, T comp)
        {
            string url = "https://api.figma.com/v1/images/" + fileId + "?ids=" + nodeId;

            if (textureScale > 1f)
            {
                url += "&scale=" + textureScale;
            }
            // request JSONNode of all image node in one call
            KeyValuePair<bool, JSONNode> results = await WebRequest(token, url, 0);

            if (results.Key)
            {
                JSONNode node = results.Value;
                var images = node["images"];
                foreach (var image in images)
                {
                    string awsImageURL = image.Value;

                    var file = fileId + " - " + nodeId.Replace(":", "_") + ".png";
                    //string filePath = Path.Combine(Application.dataPath, DTUtils.FIGMA_TEXTURE_DIR, fileId, file);

                    if (!useDownloaded)
                    {
                        texture = await DownloadTexture(awsImageURL);
                    }
                    texture = await SaveImage(fileId, nodeId, awsImageURL, comp, figmaIndex, false);
                }
                return true;
            }
            return false;
        }


        public static async Task<Texture2D> DownloadTexture(string url)
        {
            UnityWebRequest request = UnityWebRequestTexture.GetTexture(url + "?size=2");
            Texture2D texture = null;
            UnityWebRequestAsyncOperation asyncOp = request.SendWebRequest();

            while (!request.isDone)
            {
                await Task.Delay(10);
            }
            if (request.result == UnityWebRequest.Result.ConnectionError)//if (request.isNetworkError || request.isHttpError)

            {
                Debug.Log(request.error);
            }
            else
            {
                while (!asyncOp.isDone)
                {
                    await Task.Delay(10);
                }
                try
                {
                    texture = (Texture2D)((DownloadHandlerTexture)request.downloadHandler).texture;
                }
                catch (InvalidOperationException exception)
                {
                    try
                    {
                        texture = (Texture2D)((DownloadHandlerTexture)request.downloadHandler).texture;
                    }
                    catch
                    {
                        Debug.LogWarning(exception);
                    }
                }
            }
            return texture;
        }

        public static async Task<Texture2D> SaveImage<T>(string fileid, string nodeid, string awsImageURL, T component, FigmaIndex indexScript, bool useDownloadedTexture)
        {

            string filename = fileid + " - " + nodeid.Replace(":", "_") + ".png";
            string filePath = Path.Combine(Application.dataPath, DTUtils.FIGMAUNITY_TEXTURE_DIR, fileid, filename);
            Texture2D texture = null;

            if (!File.Exists(filePath))
            {
                texture = await FigmaOCUICore.DownloadTexture(awsImageURL);
            }
            else if (!useDownloadedTexture)
            {
                texture = await FigmaOCUICore.DownloadTexture(awsImageURL);
            }

            Texture2D textureFile = null;


#if UNITY_EDITOR
            string texturePath = AssetDatabase.GetAssetPath(texture);
            string figmaPath = Path.Combine(Application.dataPath, DTUtils.FIGMAUNITY_TEXTURE_DIR, fileid);
            if (!Directory.Exists(figmaPath))
            {
                Directory.CreateDirectory(figmaPath);
            }

            var file = fileid + " - " + nodeid.Replace(":", "_") + ".png";
            if (texture != null)
            {
                var path = Path.Combine(figmaPath, file);
                byte[] bytes = texture.EncodeToPNG();
                File.WriteAllBytes(path, bytes);
                AssetDatabase.Refresh();
            }

            if (String.IsNullOrEmpty(texturePath))
            {
                texturePath = Path.Combine("Assets", DTUtils.FIGMAUNITY_TEXTURE_DIR, fileid, file);
            }

            textureFile = AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(texturePath) as Texture2D;
            EditorGUIUtility.PingObject(textureFile);

            if (textureFile != null)
            {
                Undo.RegisterCreatedObjectUndo(textureFile, "Created Texture");
            }

            if (texture != null)
            {
                // Change to Sprite Asset //
                TextureImporter importer = AssetImporter.GetAtPath(texturePath) as TextureImporter;
                importer.textureType = TextureImporterType.Sprite;
                importer.SaveAndReimport();
            }
#else
            textureFile = texture;
#endif

#if OCUI
            if (component != null && component.GetType() == typeof(ProtokitUIPanel))
            {
                ProtokitUIPanel uiPanelScript = component as ProtokitUIPanel;
#if UNITY_EDITOR
                if (uiPanelScript != null)
                {
                    Undo.RecordObject((UnityEngine.Object)uiPanelScript, "setTexture");
                }
#endif
                uiPanelScript.SetImage(textureFile);
            }
#else
            if (component.GetType() == typeof(RawImage))
            {
                RawImage rawImageComp = component as RawImage;
                rawImageComp.texture = textureFile;
            }
#endif
            if (indexScript != null)
            {
                indexScript.ImageSrc = awsImageURL;
                indexScript.Texture = textureFile;
            }
            if (String.IsNullOrEmpty(awsImageURL))
            {
                Debug.LogError("Could not sync image for: " + nodeid);
            }

            return textureFile;
        }

        public static FigmaNodeType NodeType(JSONNode node, List<JSONNode> childNodes)
        {
            return FigmaNodeType.MaskedGroup;
        }

        public static FigmaIndex AttachIndexScript(GameObject gameObj, string nodeId, string fileId, string imageURL, string nodeIdTree, FigmaSettings figmaSettings)
        {
            FigmaIndex indexScript = null;

            if (gameObj != null)
            {
                indexScript = gameObj.GetComponent<FigmaIndex>();
                if (indexScript == null)
                {
                    indexScript = gameObj.AddComponent<FigmaIndex>();
                    indexScript.NodeId = nodeId;
                    indexScript.FileId = fileId;
                    indexScript.ImageSrc = imageURL;
                    indexScript.IgnoreEffects = figmaSettings.ignoreEffects;
                    indexScript.TextureScale = figmaSettings.textureScale;
                    indexScript.TurnOnAutoLayout = figmaSettings.turnOnAutoLayout;
                    indexScript.ForceFlat = figmaSettings.forceFlat;
                    indexScript.NodeIdTree = nodeIdTree;
                }
            }


            return indexScript;
        }

#if OCUI
        public static void SetImageColor(ProtokitUIPanel ocPanelComp, JSONNode node)
        {
            Color fillColor = new Color(1f, 1f, 1f, 1f);
            if (node != null && node["fills"][0].HasKey("color"))
            {
                JSONNode fillColorVal = node["fills"][0]["color"];
                fillColor.r = fillColorVal["r"].AsFloat;
                fillColor.g = fillColorVal["g"].AsFloat;
                fillColor.b = fillColorVal["b"].AsFloat;
                fillColor.a = fillColorVal["a"].AsFloat;
            }

            ocPanelComp.color = fillColor;
            ocPanelComp.SetColorA(fillColor);
        }
#else
        public static void SetImageColor(RawImage rawImageComp, JSONNode node)
        {
            if (node["fills"][0].HasKey("color"))
            {
                JSONNode fillColorVal = node["fills"][0]["color"];

                Color fillColor = new Color(fillColorVal["r"].AsFloat,
                    fillColorVal["g"].AsFloat,
                    fillColorVal["b"].AsFloat,
                    fillColorVal["a"].AsFloat);
                rawImageComp.color = fillColor;
            }
        }
#endif

#if OCUI
        public static void FindStateNodes(JSONNode node)
        {
            JSONNode children = null;
            List<JSONNode> childNodes = null;

            // Step 1: Iterate over complete JSON structure to find out all the nodes that are transition nodes
            // Branch of a node that is not visible will not be iterated.
            if ((node != null && (!node.HasKey("visible") || node["visible"].AsBool == true)))
            {
                if (node.HasKey("transitionNodeID") && node["transitionNodeID"] != null)
                {
                    if (!StateNodes.ContainsKey(node["id"]))
                    {
                        StateNodes.Add(node["id"], node);
                    }
                    if (!StateNodes.ContainsKey(node["transitionNodeID"]))
                    {
                        StateNodes.Add(node["transitionNodeID"], null);
                    }
                }
                if (StateNodes.ContainsKey(node["id"]) && StateNodes[node["id"]] == null)
                {
                    StateNodes[node["id"]] = node;
                }

                if (node.HasKey("children"))
                {
                    children = node["children"];
                    childNodes = new List<JSONNode>();
                    foreach (JSONNode childNode in children)
                    {
                        childNodes.Add(childNode);
                    }
                    if (childNodes.Count <= 0)
                    {
                        childNodes = null;
                    }
                }
            }
            if (childNodes != null)
            {
                for (int i = 0; i < childNodes.Count; i++)
                {
                    FindStateNodes(childNodes[i]);
                }
            }
        }

        public static void IterateJSON(JSONNode node, Action<JSONNode> callBack = null)
        {
            JSONNode children = null;
            List<JSONNode> childNodes = null;

            // Step 1: Iterate over complete JSON structure to find out all the nodes that are transition nodes
            // Branch of a node that is not visible will not be iterated.
            if ((!node.HasKey("visible") || node["visible"].AsBool == true))
            {
                if (callBack != null)
                {
                    callBack(node);
                }

                if (node.HasKey("children"))
                {
                    children = node["children"];
                    childNodes = new List<JSONNode>();
                    foreach (JSONNode childNode in children)
                    {
                        childNodes.Add(childNode);
                    }
                    if (childNodes.Count <= 0)
                    {
                        childNodes = null;
                    }
                }
            }
            if (childNodes != null)
            {
                for (int i = 0; i < childNodes.Count; i++)
                {
                    IterateJSON(childNodes[i], callBack);
                }
            }
        }

        public static void CollectMissingBaseNodes(JSONNode node)
        {
            List<JSONNode> childNodes = null;
            if (StateNodes.ContainsKey(node["id"]) && StateNodes[node["id"]] == null)
            {
                StateNodes[node["id"]] = node;
            }
            if (childNodes != null)
            {
                for (int i = 0; i < childNodes.Count; i++)
                {
                    FindStateNodes(childNodes[i]);
                }
            }
        }

        public static void FillStateNodes(JSONNode node)
        {
            if (node.HasKey("transitionNodeID") && node["transitionNodeID"] != null)
            {
                if (!StateNodes.ContainsKey(node["id"]))
                {
                    StateNodes.Add(node["id"], node);
                }
                if (!StateNodes.ContainsKey(node["transitionNodeID"]))
                {
                    StateNodes.Add(node["transitionNodeID"], null);
                }
            }
            if (StateNodes.ContainsKey(node["id"]) && StateNodes[node["id"]] == null)
            {
                StateNodes[node["id"]] = node;
            }
        }

        /*        public static void TraverseStateNodes()
                {
                    foreach (var entry in StateNodes)
                    {
                        int level = 0;
                        KeyValuePair<int, JSONNode> levelAndBase = new KeyValuePair<int, JSONNode>(level, entry.Value);
                        FindRootNodeAndLevel(entry.Value, level, out levelAndBase);
                        //   _________________________________
                        //  | Node_id | (level ,  baseNode)   |
                        //  |_________|_______________________|

                        StateNodeInfo stateNodeInfo = new StateNodeInfo();
                        stateNodeInfo.Level = levelAndBase.Key;
                        stateNodeInfo.BaseNode = levelAndBase.Value;
                        stateNodeInfo.NodeId = entry.Key;
                        stateNodeInfo.Node = entry.Value;
                        if (!StateNodeInfoDict.ContainsKey(entry.Key))
                        {
                            StateNodeInfoDict.Add(entry.Key, stateNodeInfo);
                        }
                        else
                        {
                            Debug.Log("Contains Key :" + entry.Key);
                        }
                        if (levelAndBase.Value != null)
                        {
                            JSONNode baseNode = levelAndBase.Value;
                            if (baseNode != null && !StateBaseNodeInfoAndGameObj.ContainsKey(baseNode["id"]))
                            {
                                StateBaseNodeInfo stateBaseNodeInfo = new StateBaseNodeInfo();
                                stateBaseNodeInfo.gameObj = null;
                                stateBaseNodeInfo.node = baseNode;
                                stateBaseNodeInfo.stateNodeType = StateNodeType.Button;
                                StateBaseNodeInfoAndGameObj.Add(baseNode["id"], stateBaseNodeInfo);
                            }
                        }

                    }
                }*/

        public static void FindRootNodeAndLevel(JSONNode node, int level, out KeyValuePair<int, JSONNode> levelAndBase)
        {
            levelAndBase = default;
            if (node != null && node.HasKey("transitionNodeID") && node["transitionNodeID"] != null)
            {
                string key = node["transitionNodeID"];
                if (StateNodes.ContainsKey(key))
                {
                    levelAndBase = new KeyValuePair<int, JSONNode>(level + 1, StateNodes[key]);
                    if (level < 6)
                    {
                        FindRootNodeAndLevel(StateNodes[key], level + 1, out levelAndBase);
                    }
                }
            }
        }

        public static void CopyRectTransfrom(RectTransform source, RectTransform destination)
        {
            destination.pivot = source.pivot;
            destination.anchorMin = source.anchorMin;
            destination.anchorMax = source.anchorMax;
            destination.position = source.position;
            destination.localRotation = source.localRotation;
            destination.localScale = source.localScale;
            destination.sizeDelta = source.sizeDelta;
        }


        public static (GameObject, SM.StateMachineBehaviour) CreateColliderNode(GameObject baseNode, JSONNode node, GameObject itkColliderObj, Transform canvasTrans, FigmaSettings figmaSettings)
        {
            string colliderName = baseNode.name + DTUtils.COLLIDER_NAME;
            FigmaIndex baseFigmaIndexComp = baseNode.GetComponent<FigmaIndex>();
            string colliderIndex = null;
            GameObject colliderGameObj = null;

            if (baseFigmaIndexComp != null)
            {
                colliderIndex = baseFigmaIndexComp.NodeId + DTUtils.COLLIDER_NAME;
            }

            if (colliderIndex != null)
            {
#if UNITY_EDITOR
                if (figmaSettings.nonDestructive)
                {
                    colliderGameObj = DTUtils.LoadCachePrefab(colliderIndex);
                }
#endif
                if (colliderGameObj == null)
                {
                    colliderGameObj = GameObject.Instantiate(itkColliderObj);
                }

                if (colliderGameObj != null)
                {
                    colliderGameObj.name = colliderName;

                    FigmaIndex indexScript = colliderGameObj.GetComponent<FigmaIndex>();
                    if (indexScript == null)
                    {
                        indexScript = colliderGameObj.AddComponent<FigmaIndex>();
                    }
                    indexScript.NodeId = colliderIndex;
                }
            }

            if (colliderGameObj != null)
            {
                colliderGameObj.transform.SetParent(baseNode.transform);
            }
            else
            {
                Debug.LogError("Collider Object not found");
            }

            RectTransform colliderRectTrans = colliderGameObj.GetComponent<RectTransform>();
            if (colliderRectTrans == null)
            {
                colliderRectTrans = colliderGameObj.AddComponent<RectTransform>();
            }

            RectTransform baseNodeRectTrans = baseNode.GetComponent<RectTransform>();

            if (colliderRectTrans != null && node != null)
            {
                RectTransform parentRectTrans = colliderGameObj.transform.parent.GetComponent<RectTransform>();

                SetSizeAndPosition(node: node, parentNode: null, rectTrans: colliderRectTrans, parentRectTrans: parentRectTrans, canvasTrans: canvasTrans,
                    nodeType: FigmaNodeType.UnKnown, scrollMode: null, figmaSettings: figmaSettings, ignoreBranch: false);
                colliderGameObj?.GetComponent<OCLayoutSize>().GetAttachData<OCInsetAttachData>()?.SetPaddingType(OCLayoutPadding.PaddingType.Relative);
            }
            CopyRectTransfrom(baseNodeRectTrans, colliderRectTrans);

            SM.StateMachineBehaviour stateMachineComp = colliderGameObj.GetComponent<SM.StateMachineBehaviour>();
            if (stateMachineComp == null)
            {
                stateMachineComp = colliderGameObj.AddComponent<SM.StateMachineBehaviour>();
            }
            SetGoupNameForInteractiveElement(colliderGameObj, node);
            return (colliderGameObj, stateMachineComp);
        }

        public static void SetupInteractiveElement(ParamGenerateHierarchy param, List<JSONNode> childNodes, JSONNode node, string fileId, GameObject baseGameObj, FigmaSettings figmaSettings)
        {
            StateNodeType variantType = VariantType(childNodes);
            GameObject itkcolliderObj = null;
            GameObject colliderGameObj = null;
            SM.StateMachineBehaviour stateMachineBehaviour = null;

            if (variantType == StateNodeType.Button)
            {
                CollectButtonStateInfo(childNodes);
                itkcolliderObj = itk_button_ColliderObj;
            }
            else if (variantType == StateNodeType.Toggle)
            {
                CollectToggleStateInfo(childNodes);
                itkcolliderObj = itk_toggle_ColliderObj;
            }

            SM.StateMachineDefinition smDef = null;
            (colliderGameObj, stateMachineBehaviour) = CreateColliderNode(baseNode: baseGameObj, node: node, itkColliderObj: itkcolliderObj, canvasTrans: CanvasTrans, figmaSettings: figmaSettings);

#if UNITY_EDITOR
            // We create StateMachineDefinition asset only in the Editor mode 
            // and when additional states are required (other then NORMAL, ACTIVE, HOVER & PRESS)
            // In the runtime mode a template of StateMachineDefinition is loaded from Resources folder

            smDef = SetupStateMachineDefinition(childNodes, fileId, node["id"]);
            if (smDef != null)
            {
                stateMachineBehaviour.Machine.Definition = smDef;
            }
#endif
            param.parentRectTrans = baseGameObj.GetComponent<RectTransform>();
            SetupStateNodes(childNodes, stateMachineBehaviour, param);
        }

        public static async void SetupStateNodes(List<JSONNode> childNodes, SM.StateMachineBehaviour stateMachineBehaviour, ParamGenerateHierarchy param)
        {
            ParamGenerateHierarchy paramChild = new ParamGenerateHierarchy(param);
            GameObject normalGameObj = null;
            GameObject activeGameObj = null;
            string stateName = null;

            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                paramChild.node = childNodes[i];
                paramChild.childIndex = i;
                paramChild.sibblingNodes = childNodes;
                param.nodeIdTree = param.nodeIdTree + NODEIDTREECONNECTOR + childNodes[i]["id"];
                (bool, GameObject) task = await GenerateHierarchyAndImageMapping(paramChild);
                GameObject stateObj = task.Item2;
                if (stateObj != null)
                {
                    stateName = SetupStateMachineEnableDisableBehaviour(stateObj, stateMachineBehaviour);
                    if (stateName == NORMAL_STATE_NAME)
                    {
                        normalGameObj = stateObj;
                    }
                    else if (stateName == ACTIVE_STATE_NAME)
                    {
                        activeGameObj = stateObj;
                    }
                }
            }

            if (activeGameObj == null && normalGameObj != null)
            {
                // If "Active" state gameobject does not exist then
                // "Default"/"Normal" gameobj will be visible during Normal & Active states

                SM.StateEnableDisableBehaviour stateOnOffComp = normalGameObj.GetComponent<SM.StateEnableDisableBehaviour>();
                if (stateOnOffComp != null)
                {
                    SM.StateRef normalStateRef = new SM.StateRef();
                    SM.StateRef activeStateRef = new SM.StateRef();
                    bool normalStateFound = stateMachineBehaviour.Machine.TryFindStateRef(NORMAL_STATE_NAME, out normalStateRef);
                    bool activeStateFound = stateMachineBehaviour.Machine.TryFindStateRef(ACTIVE_STATE_NAME, out activeStateRef);
                    SM.StateRef[] allStates = { normalStateRef, activeStateRef };
                    if (normalStateFound && activeStateFound)
                    {
                        stateOnOffComp.ReferenceState = new SM.StatesRef(normalStateRef, activeStateRef);
                    }
                }
            }
        }
        public static string SetupStateMachineEnableDisableBehaviour(GameObject gameObj, SM.StateMachineBehaviour stateMachineBehaviour)
        {
            string stateName = null;
            SM.StateEnableDisableBehaviour stateOnOffComp = gameObj.GetComponent<SM.StateEnableDisableBehaviour>();
            if (stateOnOffComp == null)
            {
                stateOnOffComp = gameObj.AddComponent<SM.StateEnableDisableBehaviour>();
            }
            if (stateOnOffComp)
            {
                stateOnOffComp.Target = stateMachineBehaviour;
                SM.StateRef stateRef = new SM.StateRef();

                stateName = FindStateNameBasedOnGameObjName(gameObj.name);
                bool stateFound = stateMachineBehaviour.Machine.TryFindStateRef(stateName, out stateRef);
                if (stateFound)
                {
                    stateOnOffComp.ReferenceState = stateRef;
                }
            }
            return stateName;
        }

        public static string FindStateNameBasedOnGameObjName(string gameObjName)
        {
            gameObjName = gameObjName.ToLower();
            if (gameObjName.Contains(DEFAULT_STATE_NAME) || gameObjName.Contains(NORMAL_STATE_NAME))
            {
                return NORMAL_STATE_NAME;
            }
            else if (gameObjName.Contains(HOVER_STATE_NAME))
            {
                return HOVER_STATE_NAME;
            }
            else if (gameObjName.Contains(ACTIVE_STATE_NAME))
            {
                return ACTIVE_STATE_NAME;
            }
            else if (gameObjName.Contains(PRESS_STATE_NAME) || gameObjName.Contains(CLICK_STATE_NAME))
            {
                return CLICK_STATE_NAME;
            }
            else
            {
                // if gameObjName is "State=Press-flat" then return "Press"
                if (gameObjName.Contains('='))
                {
                    gameObjName = gameObjName.Split('=')[1];
                }
                if (gameObjName.Contains('-'))
                {
                    gameObjName = gameObjName.Split('-')[0];
                }
                return gameObjName;
            }
        }

        public static void SetGoupNameForInteractiveElement(GameObject colliderGameObj, JSONNode node)
        {
            string groupName = node["sharedPluginData"][PLUGIN_OSIG_FU][PLUGIN_INTERACTIVE_GROUP_NAME];
            FigmaInteractiveElement figmaButton = colliderGameObj.GetComponent<FigmaInteractiveElement>();
            figmaButton.InteractiveGroupName = groupName;
        }

#endif
        public static void LoadStateMachineAssetsFromResources()
        {
            // Load required assets from Resources folder
            if (button_stateMachine_def == null)
            {
                button_stateMachine_def = Resources.Load(DTUtils.BUTTON_SM_DEF_NAME) as ScriptableObject;
            }

            if (toggle_stateMachine_def == null)
            {
                toggle_stateMachine_def = Resources.Load(DTUtils.TOGGLE_SM_DEF_NAME) as ScriptableObject;
            }

            if (itk_button_ColliderObj == null)
            {
                itk_button_ColliderObj = Resources.Load(DTUtils.ITK_BUTTON_COLLIDER_NAME) as GameObject;
            }
            if (itk_toggle_ColliderObj == null)
            {
                itk_toggle_ColliderObj = Resources.Load(DTUtils.ITK_TOGGLE_COLLIDER_NAME) as GameObject;
            }

        }

        public static void SetupBaseNodes(Dictionary<string, StateBaseNodeInfo> stateBaseNodeInfoAndGameObj, FigmaSettings figmaSettings)
        {
            // TODO : Remove or deprecate this function
            foreach (var item in stateBaseNodeInfoAndGameObj)
            {
                string baseNodeId = item.Key;
                StateBaseNodeInfo stateBaseNodeInfo = item.Value;
                GameObject baseNodeGameObject = stateBaseNodeInfo.gameObj;
                JSONNode baseNodeJSON = stateBaseNodeInfo.node;
                StateNodeType baseNodeType = stateBaseNodeInfo.stateNodeType;

                if (baseNodeGameObject != null)
                {
                    /*TODO: Once button (created using prototype section) is removed
                          following will not be needed
                           - buttonGrp
                           - StateNodes
                           - do another round of checking about what else is not needed
                    */


                    if (baseNodeJSON == null)
                    {
                        foreach (var item2 in StateNodeInfoDict)
                        {
                            StateNodeInfo stateNodeInfo = item2.Value;
                            if (stateNodeInfo.BaseNode["id"] == baseNodeId)
                            {
                                baseNodeJSON = stateNodeInfo.BaseNode;
                            }
                        }
                    }
                    // Step 2: Create (ITK) Collider
                    GameObject colliderGameObj = null;
                    SM.StateMachineBehaviour stateMachineComp = null;
                    GameObject itkcolliderObj = null;
                    String defaultStateName = String.Empty;
                    SM.StateMachineDefinition smDef = default;
                    switch (baseNodeType)
                    {
                        case StateNodeType.Button:
                            itkcolliderObj = itk_button_ColliderObj;
                            defaultStateName = NORMAL_STATE_NAME;
                            smDef = (SM.StateMachineDefinition)button_stateMachine_def; ;
                            break;
                        case StateNodeType.Toggle:
                            itkcolliderObj = itk_toggle_ColliderObj;
                            defaultStateName = ON_STATE_NAME;
                            smDef = (SM.StateMachineDefinition)toggle_stateMachine_def;
                            break;
                    }

                    (colliderGameObj, stateMachineComp) = CreateColliderNode(baseNode: baseNodeGameObject, node: baseNodeJSON, itkColliderObj: itkcolliderObj, canvasTrans: CanvasTrans, figmaSettings: figmaSettings);

                    //Step 3: Setup/Config State machine
                    if (stateMachineComp != null)
                    {
                        SM.StateMachine machine = new SM.StateMachine();
                        machine.Definition = smDef;
                        stateMachineComp.Machine = machine;

                        // Set collider gameobject in the dictionary as baseNodeGameObject so that StateMachine Behaviour 
                        // can be linked for all states of a button.
                        foreach (var item2 in StateNodeInfoDict)
                        {
                            StateNodeInfo stateNodeInfo = item2.Value;
                            if (stateNodeInfo.BaseNode["id"] == baseNodeId)
                            {
                                stateNodeInfo.BaseGameObj = colliderGameObj;
                            }
                        }
                        SM.StateEnableDisableBehaviour stateOnOffComp = baseNodeGameObject.GetComponent<SM.StateEnableDisableBehaviour>();
                        if (stateOnOffComp == null)
                        {
                            stateOnOffComp = baseNodeGameObject.AddComponent<SM.StateEnableDisableBehaviour>();
                        }
                        if (stateOnOffComp)
                        {
                            stateOnOffComp.Target = stateMachineComp;
                            SM.StateRef stateRef = new SM.StateRef();

                            bool stateFound = stateMachineComp.Machine.TryFindStateRef(defaultStateName, out stateRef);
                            if (stateFound)
                            {
                                stateOnOffComp.ReferenceState = stateRef;
                            }
                        }
                    }
                    FigmaButton figmaButton = colliderGameObj.GetComponent<FigmaButton>();
                    //figmaButton?.UpdateColliders();
                }
            }
        }

        public static void SetupStateNodes(Dictionary<string, StateNodeInfo> StateNodeInfoDict, Transform canvasTrans, FigmaSettings figmaSettings, bool ignoreBranch)
        {
            // TODO : Remove or deprecate this function
            foreach (var item in StateNodeInfoDict)
            {
                StateNodeInfo stateNodeInfo = item.Value;
                if (stateNodeInfo != null && stateNodeInfo.GameObj != null && stateNodeInfo.BaseGameObj != null)
                {
                    SM.StateEnableDisableBehaviour stateOnOffComp = stateNodeInfo.GameObj.GetComponent<SM.StateEnableDisableBehaviour>();
                    SM.StateMachineBehaviour stateMachineComp = null;

                    stateNodeInfo.GameObj.transform.SetParent(stateNodeInfo.BaseGameObj.transform.parent);
                    RectTransform rectTrans = stateNodeInfo.GameObj.GetComponent<RectTransform>();
                    RectTransform parentRectTrans = stateNodeInfo.BaseGameObj.transform.parent.GetComponent<RectTransform>();
                    JSONNode node = stateNodeInfo.Node != null ? stateNodeInfo.Node : stateNodeInfo.BaseNode;
                    SetSizeAndPosition(node: node, parentNode: null, rectTrans: rectTrans, parentRectTrans: parentRectTrans,
                        canvasTrans: canvasTrans, nodeType: FigmaNodeType.UnKnown, scrollMode: null, figmaSettings: figmaSettings, ignoreBranch: ignoreBranch);

                    if (stateOnOffComp == null)
                    {
                        stateOnOffComp = stateNodeInfo.GameObj.AddComponent<SM.StateEnableDisableBehaviour>();
                    }
                    if (stateOnOffComp != null)
                    {
                        stateMachineComp = stateNodeInfo.BaseGameObj.GetComponent<SM.StateMachineBehaviour>();
                        stateOnOffComp.Target = stateMachineComp;
                        SM.StateRef stateRef = new SM.StateRef();
                        bool stateFound = false;
                        switch (stateNodeInfo.StateType)
                        {
                            case StateType.Normal:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(NORMAL_STATE_NAME, out stateRef);
                                break;
                            case StateType.Hover:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(HOVER_STATE_NAME, out stateRef);
                                break;
                            case StateType.Click:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(CLICK_STATE_NAME, out stateRef);
                                break;
                            case StateType.Active:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(ACTIVE_STATE_NAME, out stateRef);
                                break;
                            case StateType.Disable:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(DISABLE_STATE_NAME, out stateRef);
                                break;
                            case StateType.On:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(ON_STATE_NAME, out stateRef);
                                break;
                            case StateType.Off:
                                stateFound = stateMachineComp.Machine.TryFindStateRef(OFF_STATE_NAME, out stateRef);
                                break;
                        }
                        if (stateFound)
                        {
                            stateOnOffComp.ReferenceState = stateRef;
                        }
                    }
                }
            }
        }


        public static async Task<string> SyncNode(string token, string fileId, string nodeId, Transform transformNode, FigmaSettings figmaSettings)
        {

            if (DTUtils.TMPFontList == null)
            {
                DTUtils.TMPFontList = FindTMProFontsInProject();
            }
            Status = "Running Figma web request";
            string url = "https://api.figma.com/v1/files/" + fileId + "/nodes?ids=" + nodeId + figmaAPICallSuffix;
            KeyValuePair<bool, JSONNode> results = await FigmaOCUICore.WebRequest(token, url, 0);

            Status = String.Empty;
            string result = null;
            // if Request is successful
            if (results.Key)
            {
                result = await FigmaOCUICore.ProcessJSONNodeAndSyncImages(token, results.Value, fileId, transformNode, figmaSettings);
            }
            return result;
        }

        public static async Task<string> ProcessJSONNodeAndSyncImages(string token, JSONNode node, string fileId, Transform layoutTrans, FigmaSettings figmaSettings)
        {
            Status = "Processing Figma JSON";
            CanvasTrans = layoutTrans.parent;
            if (CanvasTrans != null)
            {
                CanvasTrans.localScale = Vector3.one;
                CanvasComp = CanvasTrans.GetComponent<Canvas>();
            }

            if (CanvasComp != null)
            {
                CanvasComp.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord2;
                CanvasComp.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord3;
            }

            FigmaOCUISceneManager figmaOCUISceneManager = CanvasTrans.GetComponent<FigmaOCUISceneManager>();
            if (figmaOCUISceneManager == null)
            {
                figmaOCUISceneManager = CanvasTrans.gameObject.AddComponent<FigmaOCUISceneManager>();
            }

            layoutTrans.localScale = Vector3.one;
#if OCUI
            FigmaOCUICore.ImageMap = new Dictionary<string, KeyValuePair<ProtokitUIPanel, FigmaIndex>>();

#else
            FigmaOCUICore.ImageMap = new Dictionary<string, KeyValuePair<RawImage, FigmaIndex>>();
#endif

            JSONNode doc = node["nodes"][0]["document"];
            if (doc == null && node.HasKey("id"))
            {
                doc = node;
            }
#if OCUI

            //FigmaOCUICore.StateNodeInfoDict.Clear();
            //FigmaOCUICore.StateNodes.Clear();
            // Pass 1
            //FigmaOCUICore.FindStateNodes(doc);
            // Pass 2 - Second pass is required because Base nodes are only identified by the state node
            //          that is connected to them. If Base node comes first in the hierarchy then their JSONNode
            //          is not captured and therefore in first pass we collect all state node id including base nodes
            //          and then in 2nd pass, we connect JSONNodes with collected ids.

            //FigmaOCUICore.FindStateNodes(doc);

            foreach (var item in FigmaOCUICore.StateNodes)
            {
                JSONNode val = item.Value;
            }

            // For reading Prototyping section of Figma
            //FigmaOCUICore.TraverseStateNodes();

#endif

#if UNITY_EDITOR
            if (figmaSettings.nonDestructive)
            {
                DTUtils.StoreTreeAsPrefabs(layoutTrans, true, 0);
            }
            LoadStateMachineAssetsFromResources();
#endif
            GameObject rootGameObj = null;
            bool status = false;
            Status = "Generating Hierarchy";
            ParamGenerateHierarchy paramGenHierarchy = new ParamGenerateHierarchy(fileId: fileId, parentRectTrans: layoutTrans as RectTransform,
                node: doc, parentNode: null, canvasTrans: CanvasTrans, level: 0, childIndex: 0,
                sibblingNodes: null, nodeIdTree: doc["id"], figmaSettings: figmaSettings);

            (status, rootGameObj) = await GenerateHierarchyAndImageMapping(paramGenHierarchy);
            Status = String.Empty;
#if OCUI
            Status = "Generating Button States";
            //FigmaOCUICore.SetupInteractiveElements(canvasTrans: CanvasTrans, ignoreBranch:false, figmaSettings: CurrentFigmaSettings);
            Status = String.Empty;
#endif
            status = await FigmaOCUICore.SyncImageMap(token, fileId, ImageMap, CurrentFigmaSettings.useDownloadedTexture, CurrentFigmaSettings.textureScale);

            SetCanvasDefaultPos(FigmaOCUICore.CanvasTrans);

            Dictionary<string, List<FigmaInteractiveElement>> groupAndButtonSets = IterateAndCollectButtonSets(rootGameObj);
            AttachInteractiveElementGroups(groupAndButtonSets);
            BringToCenter(rootGameObj.transform, rootGameObj.transform.parent);
            return "Completed";
        }

        public static Vector2 ShadowEffectSize(JSONNode node)
        {
            Vector2 shadowSize = new Vector2(0, 0);
            if (node != null && node.HasKey("effects") && node["effects"].Count > 0)
            {
                JSONArray effectLayers = node["effects"].AsArray;
                for (int i = 0, count = node["effects"].Count; i < count; i++)
                {
                    if (node["effects"][i] != null &&
                        (node["effects"][i].HasKey("visible") == false || node["effects"][i]["visible"] == true) &&
                         node["effects"][i]["type"] == "DROP_SHADOW")
                    {
                        float blurSpread = node["effects"][i]["radius"].AsFloat * 2;
                        if (shadowSize.x < blurSpread)
                        {
                            shadowSize.x = blurSpread;
                        }
                        if (shadowSize.y < blurSpread)
                        {
                            shadowSize.y = blurSpread;
                        }
                    }

                }
            }
            return shadowSize;
        }

        public static void BringToCenter(Transform sourceTrans, Transform targetTrans)
        {
            RectTransform rectTrans = sourceTrans.GetComponent<RectTransform>();
            if (rectTrans == null)
            {
                return;
            }

            Vector2 centerPos = new Vector2(0.5f, 0.5f);
            rectTrans.pivot = centerPos;
            rectTrans.anchoredPosition = centerPos;
            if (targetTrans == null)
            {
                rectTrans.position = Vector3.zero;
            }
            else
            {
                rectTrans.position = targetTrans.GetComponent<RectTransform>().position;
            }

        }

        public static void SetCanvasDefaultPos(Transform canvasTrans)
        {
            canvasTrans.localScale = DTUtils.CANVAS_SCALE;
            Vector3 canvasPos = canvasTrans.position;
            if (canvasPos.z == 0.0f)
            {
                canvasPos.z = DTUtils.DEFAULT_CANVAS_DIST;
                canvasTrans.position = canvasPos;
            }
        }
        public static void SetSizeAndPosition(JSONNode node, JSONNode parentNode, RectTransform rectTrans, RectTransform parentRectTrans,
            Transform canvasTrans, FigmaNodeType nodeType, ScrollMode? scrollMode, bool ignoreBranch, FigmaSettings figmaSettings)
        {
            /*

            Absolute value coming from Figma already compensate for rotation of

            objects / layer so instead of using relative transformation,
             we are calculating relative transformation by this formula:
            relative_value = absolute_value_of_parent - absolute_value_of_itself

             Rotation adds slightly more complexity because in Figma
              - Position is calculated from top - left i.e.
                  translation pivot is at top - left
                - Rotation always happens from the center of object i.e
                  rotation pivot is at center

             And then there are pivots of layout component as well in Unity.


            float rotation = (float)(180.0f / Math.PI) * (float)Math.Atan2(
                -node["relativeTransform"][1][0].AsFloat,
                  node["relativeTransform"][0][0].AsFloat);

            if (rotation != 0) {
                rectTrans.Rotate(new Vector3(0, 0, rotation));
            }


             We are calculating relative position from absolute postion using
             following formula:

                relative_pos.x =   self_abs_pos.x - parent_abs_pos.x
                relative_pos.y = -(self_abs_pos.y - parent_abs_pos.y)

            */

            if (scrollMode != ScrollMode.NoScroll)
            {
                Debug.Log(node["name"]);
            }
            Vector2 absolutePosition;
            JSONNode absoluteBoundingBox = null;
            if (!node.HasKey("absoluteBoundingBox"))
            {
                if (!node.HasKey("children"))
                {
                    Debug.LogError("Empty Page Node");
                    return;
                }
                absoluteBoundingBox = node["children"][0]["absoluteBoundingBox"];
            }
            else
            {
                absoluteBoundingBox = node["absoluteBoundingBox"];
            }
            absolutePosition = new Vector2(absoluteBoundingBox["x"].AsFloat, -absoluteBoundingBox["y"].AsFloat);

            Vector2 relativePosition = absolutePosition;

            if (parentNode != null)
            {
                relativePosition.x -= parentNode["absoluteBoundingBox"]["x"].AsFloat;
                relativePosition.y -= parentNode["absoluteBoundingBox"]["y"].AsFloat;
            }

            // To set position using relative value
            // Vector2 position = new Vector2(node["relativeTransform"][0][2].AsFloat,-node["relativeTransform"][1][2].AsFloat);

            // If width or height is less than 1 then set w/h to 20.
            // 20 is an experimental value based on "Arrow" shape of Figma where head of arrow is ~20 pixels wide
            // When width of arrow is read, Figma gives it as 0 pixels

            float width = 1.0f > absoluteBoundingBox["width"].AsFloat ? 20.0f : absoluteBoundingBox["width"].AsFloat;
            float height = 1.0f > absoluteBoundingBox["height"].AsFloat ? 20.0f : absoluteBoundingBox["height"].AsFloat;

            Vector3 size = new Vector3(width, height, 1);
            size[0] = size[0] == 0 ? 1 : size[0];
            size[1] = size[1] == 0 ? 1 : size[1];

            if (figmaSettings.ignoreEffects && nodeType == FigmaNodeType.Image && node.HasKey("effects"))
            {
                Vector2 shadowSpread = ShadowEffectSize(node);
                size.x += shadowSpread.x;
                size.y += shadowSpread.y;
                absolutePosition.x -= shadowSpread.x;
                absolutePosition.y += shadowSpread.y;
            }


            bool isPageNode = false;
            if (parentRectTrans != null && parentRectTrans.parent != null)
            {
                isPageNode = parentRectTrans.parent.GetComponent<Canvas>() != null ? true : false;
            }

            if (nodeType == FigmaNodeType.Text)
            {
                // Text Mesh Pro needs ~1x2 pixels bigger size
                size.x += 1;
                size.y += 2;
            }

            if (parentRectTrans != null && parentRectTrans.GetComponent<FigmaOCUILayout>() != null)
            {
                // For "Page" node
                // rectTrans.anchoredPosition3D = Vector3.zero;
            }

#if OCUI
            OCLayoutSize layoutSizeScript = rectTrans.GetComponent<OCLayoutSize>();
            if (layoutSizeScript != null)
            {
                layoutSizeScript.enabled = false;
            }
#endif
            Vector3 rectPos = Vector3.zero;
            rectTrans = DTUtils.SetRectTransformAnchor(rectTrans);
            rectPos.x = absolutePosition.x;
            rectPos.y = absolutePosition.y;
            RectTransform canvasRectTrans = canvasTrans.GetComponent<RectTransform>();

            Vector3 testPos = canvasRectTrans.localToWorldMatrix.MultiplyVector(Vector3.one);

            /*            Vector3 adjustedPos = canvasRectTrans.localToWorldMatrix.MultiplyVector(rectPos);
                        adjustedPos = new Vector3(adjustedPos.x / canvasRectTrans.localScale.x,
                                                      adjustedPos.y / canvasRectTrans.localScale.y,
                                                      adjustedPos.z / canvasRectTrans.localScale.z);
                        rectTrans.anchoredPosition3D = adjustedPos;*/
            rectTrans.anchoredPosition3D = rectPos;
            rectTrans.position = rectPos;
            Vector3 rectSize = new Vector3();
            rectSize.x = size.x;
            rectSize.y = size.y;
            rectSize.z = size.z;
            rectTrans.sizeDelta = canvasTrans.localToWorldMatrix.inverse.MultiplyVector(rectSize);

#if OCUI
            StackDirection stackDirection = StackDirection.None;
            StackXAlignment stackXAlign = StackXAlignment.None;
            StackYAlignment stackYAlign = StackYAlignment.None;
            float spacing = 0f;
            float[] padding_top_left_bot_right = { 0, 0, 0, 0 };

            List<JSONNode> childNodes = FindChildNodes(node); // No need of adding layoutStack component when there is only one child or no child.
            if (node.HasKey("layoutMode") && !String.IsNullOrEmpty(node["layoutMode"].ToString()) && childNodes != null && childNodes.Count > 1)
            {
                stackDirection = ReadStackDirectionFromJSON(node);
                spacing = ReadStackSpacingFromJSON(node);
                padding_top_left_bot_right = ReadPaddingFromJSON(node);
                (stackXAlign, stackYAlign) = ReadStackAlignmentFromJSON(node);

                // This is a hack to avoid using OCLayoutStack component when "AutoLayout" component in Figma is set to "Fixed" width or height
                // Because we can not define fixed/desired height and width in OCLayoutStack component we just dont use it in this case.
                if ((node.HasKey("primaryAxisSizingMode") && node["primaryAxisSizingMode"].ToString().Contains("FIXED"))
                    || (node.HasKey("counterAxisSizingMode") && node["counterAxisSizingMode"].ToString().Contains("FIXED")))
                {
                    figmaSettings.turnOnAutoLayout = false;
                }
            }

            SetOCLayoutComp(gameObj: rectTrans.gameObject, rectTrans: rectTrans, parentRectTrans: parentRectTrans, size: new Vector2(size[0], size[1]),
                scrollMode: scrollMode, relativePosition: relativePosition, figmaSettings: figmaSettings,
                stackDirection: stackDirection, stackXAlign: stackXAlign, stackYAlign: stackYAlign,
                spacing: spacing, padding_top_left_bot_right: padding_top_left_bot_right, ignoreBranch: ignoreBranch);
#endif
        }
        public static List<JSONNode> FindChildNodes(JSONNode node)
        {
            List<JSONNode> childNodes = null;
            JSONNode children = null;
            // some node have "children" inside "document" and some have "children" directly under.
            JSONNode nodeSegment = node.HasKey("document") ? node["document"] : node;


            if (nodeSegment != null && nodeSegment.HasKey("children"))
            {
                children = nodeSegment["children"];
                childNodes = new List<JSONNode>();
                foreach (JSONNode childNode in children)
                {
                    childNodes.Add(childNode);
                }
                if (childNodes.Count <= 0)
                {
                    childNodes = null;
                }
            }
            return childNodes;
        }

        public static T FindComponentOnClosestAncestor<T>(Transform trans)
        {
            Transform parentTrans = trans.parent;
            T component = default;
            while (parentTrans != null && component == null)
            {
                component = parentTrans.GetComponent<T>();
                parentTrans = parentTrans.parent;
            }
            return component;
        }

        public static bool AnyNodeMask(List<JSONNode> nodes)
        {
            bool anyMask = false;
            if (nodes == null)
            {
                return anyMask;
            }
            for (int i = 0, count = nodes.Count; i < count; i++)
            {
                if (nodes[i].HasKey("isMask") && nodes[i]["isMask"].AsBool == true)
                {
                    anyMask = true;
                    break;
                }
            }
            return anyMask;
        }
        public static Transform FindTransformWithNodeID(Transform trans, string nodeId)
        {
            // Find the child transform node and matches the given nodeId in FigmaIndex script

            Transform childTransWithNodeId = null;
            for (int i = 0, count = trans.childCount; i < count; i++)
            {
                Transform child = trans.GetChild(i);
                FigmaIndex figmaIndex = child.GetComponent<FigmaIndex>();
                if (figmaIndex != null && nodeId == figmaIndex.NodeId)
                {
                    childTransWithNodeId = child;
                    break;
                }
            }

            return childTransWithNodeId;
        }
        public static Dictionary<JSONNode, List<JSONNode>> FindGrandChildNodes(JSONNode node, List<JSONNode> childNodes = null)
        {
            Dictionary<JSONNode, List<JSONNode>> grandChildren = new Dictionary<JSONNode, List<JSONNode>>();
            if (childNodes == null)
            {
                childNodes = FindChildNodes(node);
            }

            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                List<JSONNode> grandChildNodes = FindChildNodes(childNodes[i]);
                if (grandChildNodes != null)
                {
                    grandChildren[childNodes[i]] = grandChildNodes;
                }
            }
            if (grandChildren.Count <= 0)
            {
                grandChildren = null;
            }
            return grandChildren;
        }

        public static JSONNode FollowingMaskNode(int childIndex, List<JSONNode> sibblingNodes)
        {
            JSONNode followingMaskNode = null;
            if (sibblingNodes == null)
            {
                return followingMaskNode;
            }
            // we will run reverse counter is order in which JSON child nodes are retrieved 
            // is inversed of the hierarchy in Figma file so to find following mask node in
            // Figma hierarchy we find preceding mask node i.e node above the current node index
            // Example
            //  FigmaFile                                  JSONNodes
            //   Group                                      Group
            //    |-- tint                                   |-- Mask
            //    |-- Mask                                   |-- tint
            //

            for (int i = childIndex; i >= 0; i--)
            {
                JSONNode node = sibblingNodes[i];
                if (node.HasKey("isMask") == true && node["isMask"].AsBool == true)
                {
                    followingMaskNode = node;
                    break;
                }
            }
            return followingMaskNode;
        }
        public static bool IsStroke(JSONNode node)
        {
            bool hasStroke = false;
            if (node.HasKey("strokeWeight") && node["strokeWeight"].AsFloat == 0)
            {
                return hasStroke;
            }
            if (node != null && node.HasKey("strokes")
                && node["strokes"][0] != null
                && (!node["strokes"][0].HasKey("opacity") || node["strokes"][0]["opacity"].AsFloat > 0))
            {
                hasStroke = true;
            }
            return hasStroke;
        }

        public static bool IsAnyFillLayerAnImage(JSONArray nodeFills)
        {
            // If any item/layer in node["fills"] is visible and Image type 
            // 

            for (int i = 0; i < nodeFills.Count; i++)
            {
                if (nodeFills[i] != null &&
                    (nodeFills[i].HasKey("visible") == false || nodeFills[i]["visible"] == true) &&
                    (nodeFills[i].HasKey("type") == true && nodeFills[i]["type"] == "IMAGE"))
                    return true;
            }
            return false;
        }

        public static bool IsAnyFillLayerAGradient(JSONArray nodeFills)
        {
            // If any item/layer in node["fills"] is visible and Gradient type 
            // 

            for (int i = 0; i < nodeFills.Count; i++)
            {
                if (nodeFills[i] != null &&
                    (nodeFills[i].HasKey("visible") == false || nodeFills[i]["visible"] == true) &&
                     (nodeFills[i].HasKey("type") == true && (nodeFills[i]["type"]).ToString().Contains("GRADIENT_")))
                    return true;
            }
            return false;
        }
        public static bool IsImageFill(JSONNode node, List<JSONNode> childNodes, Dictionary<JSONNode, List<JSONNode>> grandChildNodes, bool forceFlat, bool ignoreEffects)
        {
            if (node == null)
            {
                return false;
            }

            if ((node.HasKey("fills") && node["fills"].Count > 0
                 && (IsAnyFillLayerAnImage(node["fills"].AsArray) || IsAnyFillLayerAGradient(node["fills"].AsArray)))
                 || forceFlat == true
                 || node["name"].ToString().ToLower().Contains("-flat")
                 || node["type"].ToString().Contains("VECTOR"))
            {
                return true;
            }
            else if (node.HasKey("type") && node["type"].Value.ToLower() == "group" && childNodes.Count == 1 && grandChildNodes == null
                  && childNodes[0]["visible"].AsBool == true && childNodes[0].HasKey("fills")
                  && (childNodes[0]["fills"][0]["type"] == "IMAGE" || childNodes[0]["fills"][1]["type"] == "IMAGE"))
            {
                // if group has only one child and no grand children
                // and the only child has fill in it.
                return true;
            }
            else if (ignoreEffects == false && node.HasKey("effects") && node["effects"].Count > 0) // If layer has effects eg: shadow
            {

                return true;
            }
            else if (node.HasKey("type") && node["type"].Value.ToLower() == "group")
            {
                if (childNodes.Count == 1 && grandChildNodes == null && childNodes[0]["type"] != "TEXT")
                // if group has only one child and no grand children and the only child is not text
                {
                    return true;
                }
                if (childNodes.Count == 2 && grandChildNodes == null && childNodes[0].HasKey("isMask") && childNodes[0]["isMask"].AsBool == true)
                // if group has 2 children and no grand children and child[0] is a mask
                {
                    return true;
                }
            }

            return false;
        }
        public static bool IsColorFill(JSONNode node)
        {
            bool colorFill = false;
            if (node != null && node.HasKey("fills") &&
                (!node["fills"][0].HasKey("visible") || node["fills"][0]["visible"].AsBool == true) &&
                node["fills"][0].HasKey("color") && node["fills"][0]["color"]["a"].AsFloat > 0)
            {

                colorFill = true;
            }
            return colorFill;
        }
        public static bool IsVisible(JSONNode node)
        {
            if (node == null)
            {
                return false;
            }
            return !node.HasKey("visible") || (node.HasKey("visible") && node["visible"].AsBool == true);
        }

        public static bool IsSelfIgnored(JSONNode node, JSONNode nextSibbling_node, JSONNode prevSibbling_node, List<JSONNode> childNodes, Dictionary<JSONNode, List<JSONNode>> grandChildNodes, bool forceFlat, bool ignoreEffects, FigmaNodeType nodeType)
        {
            if (nodeType == FigmaNodeType.Mask)
            {
                return true;
            }

            if (IsImageFill(node, childNodes, grandChildNodes, forceFlat, ignoreEffects) && prevSibbling_node != null && prevSibbling_node.HasKey("isMask") && prevSibbling_node["isMask"].AsBool == true && prevSibbling_node.HasKey("type")
                                  && nextSibbling_node != null && nextSibbling_node.HasKey("isMask") && nextSibbling_node["isMask"].AsBool == true && nextSibbling_node.HasKey("type")
                                  && childNodes == null)
            {
                return true;
            }

            else if (IsImageFill(node, childNodes, grandChildNodes, forceFlat, ignoreEffects) && prevSibbling_node != null && prevSibbling_node.HasKey("isMask") && prevSibbling_node["isMask"].AsBool == true
                                  && prevSibbling_node.HasKey("type") && prevSibbling_node["type"].Value.ToLower().Contains("group")
                                  && childNodes == null)
            {
                return true;
            }

            if (node.HasKey("type") && node["type"].Value.ToLower() == "group" &&
                node.HasKey("isMask") && node["isMask"].AsBool == true &&
                (node.HasKey("fills") == false || (node.HasKey("fills") &&
                node["fills"].AsBool && node["fills"][0]["type"] != "IMAGE")))
            {
                // If mask group has image fill then it should not be ignored
                return true;
            }
            float maxFillOpacity = FindMaxFillOpacity(node);

            if (node.HasKey("blendMode") && node["blendMode"] == "PASS_THROUGH" && (maxFillOpacity > -1.0f && maxFillOpacity < 0.01f))
            {
                // TRICKY PART: 
                // we want to ignore the layers and hierarchy that have opacity set in Fimga as 0. But JSONNode does not contain the opacity information
                // so we go through all the fill colors of the layer and then find out max opacity value in the fills, if maxOpacity is 0.0 or close to 0.0 then 
                // we ignore the layer.
                return true;
            }

            /* if (node.HasKey("isMask") && node["isMask"].AsBool == true && node.HasKey("fills") && node["fills"][0]["type"] != "IMAGE")
            {
                // TODO: Create it as a masking layer
                return true;
            }*/

            return false;
        }

        public static bool IsBranchIgnored(JSONNode node, List<JSONNode> childNodes, Dictionary<JSONNode, List<JSONNode>> grandChildNodes, bool forceFlat, bool ignoreEffects, FigmaNodeType nodeType)
        {
            if (forceFlat)
            {
                Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because it is forced to flat");
                return true;
            }

            if (nodeType == FigmaNodeType.Mask)
            {
                Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because it is a mask node");
                return true;
            }

            if (node["name"].Value.ToLower().Contains("-flat"))
            {
                Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because of -flat suffix");
                return true;
            }

            if (node.HasKey("type") && node["type"].Value.ToLower() == "group" && node.HasKey("isMask") && node["isMask"].AsBool == true)
            {
                Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because it is a masked group");
                return true;
            }

            if (node.HasKey("type") && node["type"].Value.ToLower() == "group")
            {
                if (childNodes.Count == 2 && grandChildNodes == null && childNodes[0].HasKey("isMask") && childNodes[0]["isMask"].AsBool == true)
                {
                    // if group has 2 children and no grand children and child[0] is a mask
                    Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because it is a group of only two children and 2nd child is mask");
                    return true;
                }
            }

            if (IsImageFill(node, childNodes, grandChildNodes, forceFlat, ignoreEffects))
            {
                Debug.Log("FigmaUnity Info: " + node["name"] + " is flat - because it has imagefill");
                return true;
            }

            return false;
        }

        public static ScrollMode FindScrollMode(JSONNode node)
        {
            ScrollMode scrollMode = ScrollMode.NoScroll;
            int scrollModeIndex = 0;
            // For testing only----
            /*            if (node["name"].ToString().Contains("Template"))
                        {
                            return true;
                        }*/
            //---------------------

            if (node != null && node.HasKey("sharedPluginData") &&
                node["sharedPluginData"].HasKey(PLUGIN_OSIG_FU) &&
                node["sharedPluginData"][PLUGIN_OSIG_FU].HasKey(PLUGIN_SCROLL_MODE))
            {
                scrollModeIndex = node["sharedPluginData"][PLUGIN_OSIG_FU][PLUGIN_SCROLL_MODE].AsInt;
                switch (scrollModeIndex)
                {
                    case 1:
                        scrollMode = ScrollMode.TopToBottom;
                        break;
                    case 2:
                        scrollMode = ScrollMode.LeftToRight;
                        break;
                    case 3:
                        scrollMode = ScrollMode.BottomToTop;
                        break;
                    case 4:
                        scrollMode = ScrollMode.RightToLeft;
                        break;
                    default:
                        scrollMode = ScrollMode.NoScroll;
                        break;
                }
            }
            return scrollMode;
        }

        public static async Task<(JSONNode, JSONNode)> TraverseNodeTreeAndGetJSONNode(string fileId, string nodeTree, string token)
        {
            JSONNode currentNode = null;
            JSONNode parentNode = null;
            string[] seperator = new string[] { "->" };
            string[] nodeIdHierarchy = nodeTree.Split(seperator, StringSplitOptions.None);
            int hierarchyRootIndex = 0;


            // Node id with "I" in them do not contain full layer information
            // so we will find out bottom most node of the branch that does not 
            // contain "I" in it.
            for (int i = nodeIdHierarchy.Length - 1; i >= 0; i--)
            {
                if (!nodeIdHierarchy[i].Contains("I"))
                {
                    hierarchyRootIndex = i;
                    break;
                }
            }

            // If hierarchyRootIndex is the last index of the node tree 
            // then we set it to second last node so that we can find out parent node as well
            // otherwise parentNode will stay null.
            //  Node Hierarchy
            //   GrandParent
            //       |-------- 
            //       |-------- Parent
            //                   | ----- 
            //                   | ----- currentNode
            //                   | -----

            if (hierarchyRootIndex == nodeIdHierarchy.Length - 1)
            {
                hierarchyRootIndex -= 1;
            }

            string baseNodeId = nodeIdHierarchy[hierarchyRootIndex];
            string nodeBaseUrl = "https://api.figma.com/v1/files/" + fileId + "/nodes?ids=" + baseNodeId + figmaAPICallSuffix;

            KeyValuePair<bool, JSONNode> nodeBaseResults = await FigmaOCUICore.WebRequest(FigmaOCUICore.Token, nodeBaseUrl, 0);
            if (!nodeBaseResults.Key && nodeBaseResults.Value == null)
            {
                Debug.Log("Couldn't update");
                return (null, null);
            }
            parentNode = nodeBaseResults.Value["nodes"][baseNodeId];

            // We will traverse parent node to find out the child that matched the id in the tree hierarchy.
            // If id matches then that the node that we are looking for.
            // Example: 
            //      node hierarchy: 1167:248->1167:250->1167:438->1167:419
            //      parent node : 1167:438 
            //      node we are looking for : 1167:419

            for (int i = hierarchyRootIndex, count = nodeIdHierarchy.Length - 1; i < count; i++)
            {
                List<JSONNode> children = FigmaOCUICore.FindChildNodes(parentNode);
                Debug.Log(nodeIdHierarchy[i + 1]);
                int index = -1;

                //children != null ? children.FindIndex(a => a["id"] == nodeIdHierarchy[i+1]) : -1;
                for (int j = 0, childCount = children.Count; j < childCount; j++)
                {
                    if (children[j].HasKey("id") && children[j]["id"] == nodeIdHierarchy[i + 1])
                    {
                        index = j;
                        break;
                    }

                }

                if (index < 0)
                {
                    break;
                }
                currentNode = children[index];
            }
            return (currentNode, parentNode);
        }


        // Deprecated function GetJSONNode
        public static async Task<(JSONNode, JSONNode)> GetJSONNode(string fileId, string nodeId, string token)
        {
            JSONNode currentNode = null;
            JSONNode parentNode = null;
            string[] nodeTree = nodeId.Split(';');
            string url = "https://api.figma.com/v1/files/" + fileId + "/nodes?ids=" + nodeId + figmaAPICallSuffix;

            KeyValuePair<bool, JSONNode> results = await FigmaOCUICore.WebRequest(token, url, 0);

            if (results.Key && results.Value.HasKey("nodes") && results.Value["nodes"].HasKey(nodeId))
            {
                JSONNode node = results.Value["nodes"][nodeId]["document"];
                if (node == null)
                {
                    string baseNodeId = nodeTree[0].Substring(0, 1).ToLower() == "i" ? nodeTree[0].Substring(1) : nodeTree[0];
                    string nodeBaseUrl = "https://api.figma.com/v1/files/" + fileId + "/nodes?ids=" + baseNodeId + figmaAPICallSuffix;

                    KeyValuePair<bool, JSONNode> nodeBaseResults = await FigmaOCUICore.WebRequest(FigmaOCUICore.Token, nodeBaseUrl, 0);
                    if (!nodeBaseResults.Key && nodeBaseResults.Value == null)
                    {
                        Debug.Log("Couldn't update");
                        return (null, null);
                    }
                    List<JSONNode> children = FigmaOCUICore.FindChildNodes(nodeBaseResults.Value["nodes"][baseNodeId]["document"]);

                    // TODO: Optimize this part for complete branch updates
                    string currentNodeId = nodeTree[0];
                    for (int i = 1, count = nodeTree.Length; i < count; i++)
                    {
                        currentNodeId += ";" + nodeTree[i];
                        for (int j = 0; j < children.Count; j++)
                        {
                            if (children[j]["id"] == currentNodeId)
                            {
                                parentNode = currentNode;
                                currentNode = children[j];
                                children = FigmaOCUICore.FindChildNodes(currentNode);
                                break;
                            }
                        }
                    }

                    if (currentNode == null)
                    {
                        //Traverse complete branch to find node if node can not be found by concatenating node ids
                        (currentNode, parentNode) = FindNodeInTree(nodeId, nodeBaseResults.Value["nodes"][baseNodeId]["document"]);
                    }
                    if (currentNode == null)
                    {
                        Debug.Log("node not found");
                    }
                }
                else
                {
                    currentNode = node;
                }
            }
            return (currentNode, parentNode);
        }

        public static (JSONNode, JSONNode) FindNodeInTree(string nodeId, JSONNode rootNode)
        {
            // Tranverses complete JSONNode tree to find the node that matches give nodeId
            JSONNode node = null;
            JSONNode parentNode = null;

            List<JSONNode> children = FigmaOCUICore.FindChildNodes(rootNode);
            if (children != null)
            {
                for (int i = 0, count = children.Count; i < count; i++)
                {
                    if (nodeId.Contains(children[i]["id"]))
                    {
                        node = children[i];
                        parentNode = rootNode;
                        return (node, parentNode);
                    }
                }
                for (int i = 0, count = children.Count; i < count; i++)
                {
                    (node, parentNode) = FindNodeInTree(nodeId, children[i]);
                    if (node != null && nodeId.Contains(node["id"]))
                    {
                        return (node, parentNode);
                    }
                }
            }
            return (node, parentNode);

        }

        public static async Task<bool> UpdateNode(FigmaIndex figmaIndex, Transform trans, bool updateBranch, bool fullNodeUpdate, JSONNode node, JSONNode parentNode, Transform canvasTrans, FigmaSettings figmaSettings)
        {
            RectTransform rectTrans = trans.GetComponent<RectTransform>();
            RectTransform parentRectTrans = trans.parent.GetComponent<RectTransform>();

            if (figmaIndex == null)
            {
                figmaIndex = trans.GetComponent<FigmaIndex>();
            }

            if (node == null)
            {
                JSONNode tempParentNode = null;
                (node, tempParentNode) = await FigmaOCUICore.TraverseNodeTreeAndGetJSONNode(figmaIndex.FileId, figmaIndex.NodeIdTree, FigmaOCUICore.Token);

                if (parentNode == null)
                {
                    parentNode = tempParentNode;
                }
            }

            if (node == null)
            {
                Debug.Log("Figma layer for : " + trans.name + "Could not be found");
                return false;
            }

            List<JSONNode> childNodes = FigmaOCUICore.FindChildNodes(node);
            Dictionary<JSONNode, List<JSONNode>> grandChildNodes = null;
            if (childNodes != null)
            {
                grandChildNodes = FigmaOCUICore.FindGrandChildNodes(node, childNodes);
            }
            FigmaNodeType nodeType = NodeType(node, childNodes, grandChildNodes, figmaSettings.forceFlat, figmaSettings.ignoreEffects);
            bool ignoreBranch = IsBranchIgnored(node, childNodes, grandChildNodes, figmaSettings.forceFlat, figmaSettings.ignoreEffects, nodeType);
            if (fullNodeUpdate)
            {
                FigmaOCUICore.SetSizeAndPosition(node: node, parentNode: parentNode, rectTrans: rectTrans, parentRectTrans: parentRectTrans,
                    canvasTrans: canvasTrans, nodeType: FigmaOCUICore.FigmaNodeType.UnKnown, scrollMode: null, ignoreBranch: ignoreBranch, figmaSettings: figmaSettings);
            }



            if (node.HasKey("thumbnailUrl") || FigmaOCUICore.IsStroke(node) || nodeType == FigmaNodeType.Image || nodeType == FigmaNodeType.MaskedGroup || IsBranchIgnored(node, childNodes, grandChildNodes, figmaSettings.forceFlat, figmaSettings.ignoreEffects, nodeType))
            {
#if OCUI
                ProtokitUIPanel ocPanelComp = trans.GetOrAddComponent<ProtokitUIPanel>();
                bool synced = await FigmaOCUICore.SyncImage(FigmaOCUICore.Token, figmaIndex.FileId, figmaIndex.NodeId, figmaIndex.Texture, (figmaIndex.TextureScale > 0 ? figmaIndex.TextureScale : 1f), false, figmaIndex, ocPanelComp);
                if (!IsBranchIgnored(node, childNodes, grandChildNodes, figmaSettings.forceFlat, figmaSettings.ignoreEffects, nodeType))
                {
                    FigmaOCUICore.SetImageColor(ocPanelComp, node);
                }
#else
                RawImage rawImageComp = trans.GetOrAddComponent<RawImage>();
                FigmaOCUICore.SyncImage(FigmaOCUICore.Token, fileId, nodeId, figmaIndex.Texture, false, figmaIndex, rawImageComp);
#endif
            }
            else if (nodeType == FigmaNodeType.Color)
            {
                ProtokitUIPanel ocPanelComp = trans.GetOrAddComponent<ProtokitUIPanel>();
                FigmaOCUICore.SetImageColor(ocPanelComp, node);
            }
            else if (nodeType == FigmaNodeType.Text)
            {
                CreateLabel(rectTrans.gameObject, node, parentRectTrans);
            }

            if (updateBranch)
            {
                if (childNodes != null && childNodes.Count > 0)
                {
                    for (int i = 0, count = childNodes.Count; i < count; i++)
                    {
                        if (IsVisible(childNodes[i]["id"]))
                        {
                            Transform childTrans = FigmaOCUICore.FindTransformWithNodeID(trans, childNodes[i]["id"]);
                            if (childTrans == null)
                            {
                                Debug.LogWarning("Could not find child " + childNodes[i]["id"] + " : " + childNodes[i]["name"] + " : " + parentNode["name"] + "->" + node["name"] + "->" + childNodes[i]["name"]);
                            }
                            else
                            {
                                bool success = await UpdateNode(null, childTrans, updateBranch, fullNodeUpdate, childNodes[i], node, canvasTrans, figmaSettings);
                            }
                        }
                    }
                }
            }
            return true;
        }
        public static FigmaNodeType NodeType(JSONNode node, List<JSONNode> childNodes, Dictionary<JSONNode, List<JSONNode>> grandChildNodes, bool forceFlat, bool ignoreEffects)
        {
            FigmaNodeType nodeType = FigmaNodeType.UnKnown;

            if (childNodes == null)
            {
                childNodes = FindChildNodes(node);
            }

            bool anyChildIsMask = false;
            if (childNodes != null)
            {
                anyChildIsMask = AnyNodeMask(childNodes);
                grandChildNodes = FindGrandChildNodes(node, childNodes);
            }

            bool hasStroke = IsStroke(node);
            bool hasColorFill = IsColorFill(node);
            bool hasImageFill = IsImageFill(node, childNodes, grandChildNodes, forceFlat, ignoreEffects);

            if (node["type"] == "TEXT")
            {
                nodeType = FigmaNodeType.Text;
            }
            else if ((node["type"] == "BOOLEAN_OPERATION" || hasStroke || hasImageFill || node.HasKey("arcData") || node.HasKey("fillGeometry"))
                 && (node.HasKey("isMask") == false || (node.HasKey("isMask") == true && node["isMask"].AsBool == false)))
            {
                nodeType = FigmaNodeType.Image;
            }
            /*            else if (grandChildNodes == null && anyChildIsMask)
                        {
                            nodeType = FigmaNodeType.Image;
                            childNodes = null;
                        }*/
            else if (node.HasKey("isMask") && node["isMask"].AsBool == true)
            {
                /*            else if (node.HasKey("type") && node["type"].Value.ToLower() == "group"
                                    && node.HasKey("isMask") && node["isMask"].AsBool == true)
                            {*/
                nodeType = FigmaNodeType.Mask;
            }

            else if (childNodes != null && grandChildNodes == null && childNodes[0] != null &&
                     childNodes.Count <= 2 &&
                     childNodes[0].HasKey("isMask") && childNodes[0]["isMask"].AsBool == true)
            {
                nodeType = FigmaNodeType.MaskedGroup;
            }
            else if (childNodes != null && grandChildNodes == null &&
                     childNodes.Count == 2 &&
                     childNodes[0] != null &&
                     //childNodes[0]["name"].ToString().ToLower().Contains("bounds") &&
                     ((childNodes[1].HasKey("type") && childNodes[1]["type"] == "BOOLEAN_OPERATION") ||
                     (childNodes[1].HasKey("isMask") && childNodes[1]["isMask"].AsBool == true)))
            {

                nodeType = FigmaNodeType.MaskedGroup;
            }

            else if (node["type"] != "TEXT" && hasColorFill)
            {
                nodeType = FigmaNodeType.Color;
            }

            else
            {
                // 5. Empty Transform Node  - Node Type
                nodeType = FigmaNodeType.Transform;
            }

            return nodeType;
        }
        public static async Task<(bool, GameObject)> GenerateHierarchyAndImageMapping(ParamGenerateHierarchy param)
        {
            if (param.node == null)
            {
                return (false, null);
            }

            bool inset = false;
            RectTransform rectTrans = null;
            GameObject gameObj = null;
            FigmaIndex indexScript = null;
            bool ignoreBranch = false;
            ScrollMode scrollMode = ScrollMode.NoScroll;
            string awsImageUrl = null;

            JSONNode nextSibbling_node = NextSibblingNode(childIndex: param.childIndex, childNodes: param.sibblingNodes);
            JSONNode prevSibbling_node = PrevSibblingNode(childIndex: param.childIndex, childNodes: param.sibblingNodes);

            List<JSONNode> childNodes = null;
            Dictionary<JSONNode, List<JSONNode>> grandChildNodes = null;

            if (param.node["name"].ToString().Contains("AppsRow"))
            {
                Debug.Log(param.node);
                Debug.Log("Breakpoint");
            }

            // Branch of a node that is not visible will not be iterated.
            bool isLayerVisible = IsVisible(param.node);// !node.HasKey("visible") || node["visible"].AsBool == true;

            if (param.node.HasKey("type") && isLayerVisible)
            {
                var t = param.node["type"];
                inset = true;
                FigmaNodeType nodeType = FigmaNodeType.UnKnown;

                childNodes = FindChildNodes(param.node);
                if (childNodes != null)
                {
                    grandChildNodes = FindGrandChildNodes(param.node, childNodes);
                }
                JSONNode followingMaskNode = (param.sibblingNodes == null) ? null : FollowingMaskNode(param.childIndex, param.sibblingNodes);

                nodeType = NodeType(param.node, childNodes, grandChildNodes, param.figmaSettings.forceFlat, param.figmaSettings.ignoreEffects);
                bool ignoreSelf = IsSelfIgnored(param.node, nextSibbling_node, prevSibbling_node, childNodes, grandChildNodes, param.figmaSettings.forceFlat, param.figmaSettings.ignoreEffects, nodeType);
                ignoreBranch = IsBranchIgnored(param.node, childNodes, grandChildNodes, param.figmaSettings.forceFlat, param.figmaSettings.ignoreEffects, nodeType);
                scrollMode = FindScrollMode(param.node);

                if (childNodes != null && childNodes[0] != null && childNodes.Count <= 1 && childNodes[0].HasKey("isMask"))
                {
                    // Ignore
                    // If a group has only one child and that only child is masking layer
                    // then it means that the masking layer is not masking anything
                    // and we ignore that group
                }

                if (ignoreSelf && ignoreBranch)
                {
                    return (true, null);
                }

                if (ignoreSelf)
                {
                    //nodeType = FigmaNodeType.UnKnown;
                    if (childNodes == null)
                    {
                        return (true, null);
                    }
                }

                // 1. Masked Group Node - Node Type
                // If a group consists multiple children and last one if the mask node
                // in that case, image of this group node is assigned here and we dont
                // have to iterate over this branch of the hierarchy tree.
                //
                if (childNodes != null && childNodes[0] != null && childNodes.Count <= 1 && childNodes[0].HasKey("isMask"))
                {
                    // Ignore
                    // If a group has only one child and that only child is masking layer
                    // then it means that the masking layer is not masking anything
                    // and we ignore that group
                }
                else if (nodeType == FigmaNodeType.MaskedGroup)
                {
                    JSONNode imageNode = param.node;//childNodes[0];
#if UNITY_EDITOR
                    if (param.figmaSettings.nonDestructive)
                    {
                        gameObj = DTUtils.LoadCachePrefab(param.node["id"]);
                    }
#endif

#if OCUI
                    ProtokitUIPanel uiPanelScript = null;
                    (gameObj, uiPanelScript, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: param.parentRectTrans, selfNode: param.node, imageNode: imageNode, imageColorNode: childNodes[childNodes.Count - 1], level: param.level, isBranchIgnored: ignoreBranch);
                    indexScript = AttachIndexScript(gameObj, param.node["id"], param.fileId, awsImageUrl, param.nodeIdTree, param.figmaSettings);
                    ImageMap[imageNode["id"]] = new KeyValuePair<ProtokitUIPanel, FigmaIndex>(uiPanelScript, indexScript);
#else
                    RawImage rawImageComp = null;
                    (gameObj, rawImageComp, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: parentRectTrans, selfNode: node, imageNode: imageNode, imageColorNode: childNodes[childNodes.Count - 1], level: level);
                    indexScript = AttachIndexScript(gameObj);
                    ImageMap[imageNode["id"]] = new KeyValuePair<RawImage, FigmaIndex>(rawImageComp, indexScript);
#endif
                    ignoreBranch = true;
                }

                // 2. Image Node - Node Type
                // A node is Image node when :
                //     1. It is not a Text type node.
                //     2. It is a terminal node.  -- x
                //     3. It has fill type as image.
                else if (nodeType == FigmaNodeType.Image)
                {
                    Color fillColor = FindFillColor(param.node, param.parentNode);

#if UNITY_EDITOR
                    if (param.figmaSettings.nonDestructive)
                    {
                        gameObj = DTUtils.LoadCachePrefab(param.node["id"]);
                        gameObj.name = param.node["name"];
                    }
#endif

#if OCUI
                    ProtokitUIPanel uiPanelScript = null;
                    (gameObj, uiPanelScript, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: param.parentRectTrans, selfNode: param.node, imageNode: param.node, imageColorNode: param.node, level: param.level, isBranchIgnored: ignoreBranch);
                    indexScript = AttachIndexScript(gameObj, param.node["id"], param.fileId, awsImageUrl, param.nodeIdTree, param.figmaSettings);
                    ImageMap[param.node["id"]] = new KeyValuePair<ProtokitUIPanel, FigmaIndex>(uiPanelScript, indexScript);
                    ApplyRoundedCorners(param.node, uiPanelScript);
#else
                    RawImage rawImageComp = null;
                    (gameObj, rawImageComp, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: parentRectTrans, selfNode: node, imageNode: node, imageColorNode: node, level: level);
                    indexScript = AttachIndexScript(gameObj);
                    ImageMap[node["id"]] = new KeyValuePair<RawImage, FigmaIndex>(rawImageComp, indexScript);
#endif
                }
                // 3. Fill Node - Node Type
                // Either 'visible' key does not exist
                // or if exists 'visible' should be true
                //else if (node.HasKey("fills") && node["fills"][0]["visible"].AsBool != false) {

                //if passthrough mode is 100% then dont add RawImage
                else if (nodeType == FigmaNodeType.Color)
                {
#if OCUI
                    ProtokitUIPanel uiPanelScript = null;
#if UNITY_EDITOR
                    if (param.figmaSettings.nonDestructive)
                    {
                        gameObj = DTUtils.LoadCachePrefab(param.node["id"]);
                        gameObj.name = param.node["name"];
                    }

#endif

                    if (gameObj == null)
                    {
                        if (followingMaskNode != null)
                        {
#if OCUI 
                            (gameObj, uiPanelScript, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: param.parentRectTrans, selfNode: param.node, imageNode: followingMaskNode, imageColorNode: followingMaskNode, level: param.level, isBranchIgnored: ignoreBranch);
                            indexScript = AttachIndexScript(gameObj, followingMaskNode["id"], param.fileId, awsImageUrl, param.nodeIdTree, param.figmaSettings);
                            ImageMap[param.node["id"]] = new KeyValuePair<ProtokitUIPanel, FigmaIndex>(uiPanelScript, indexScript);
#else
                            RawImage rawImageComp = null;
                            (gameObj, rawImageComp, rectTrans) = CreateImage(gameObj: gameObj, parentRectTrans: parentRectTrans, selfNode: node, imageNode: node, imageColorNode: node, level: level);
                            indexScript = AttachIndexScript(gameObj);
                            ImageMap[node["id"]] = new KeyValuePair<RawImage, FigmaIndex>(rawImageComp, indexScript);
#endif
                        }
                        else
                        {
                            gameObj = DTUtils.InstantiateImageCard(param.node["name"], param.parentRectTrans.transform, param.node, param.level);
                        }

                    }
                    indexScript = AttachIndexScript(gameObj, param.node["id"], param.fileId, awsImageUrl, param.nodeIdTree, param.figmaSettings);
#else
                    gameObj = new GameObject(node["name"]);
                    RawImage rawImageComp = gameObj.AddComponent<RawImage>();
                    indexScript = AttachIndexScript(gameObj);
#endif
                    if (param.parentRectTrans != null)
                    {
                        gameObj.transform.SetParent(param.parentRectTrans.transform);
                    }

                    Color fillColor = FindFillColor(param.node, param.parentNode);

#if OCUI
                    uiPanelScript = gameObj.GetComponent<ProtokitUIPanel>();
                    uiPanelScript.SetColorA(fillColor);
                    ApplyRoundedCorners(param.node, uiPanelScript);
#else
                    rawImageComp.color = fillColor;
#endif

                    rectTrans = gameObj.GetComponent<RectTransform>();
                }
                else
                {
#if UNITY_EDITOR
                    if (param.figmaSettings.nonDestructive)
                    {
                        gameObj = DTUtils.LoadCachePrefab(param.node["id"]);
                        gameObj.name = param.node["name"];
                    }
#endif

                    if (gameObj == null)
                    {
                        gameObj = new GameObject(param.node["name"]);
                    }

                    rectTrans = gameObj.GetComponent<RectTransform>();

                    if (rectTrans == null)
                    {
                        rectTrans = gameObj.AddComponent<RectTransform>();
                    }

                    rectTrans.name = param.node["name"];

                    if (param.parentRectTrans != null)
                    {
                        rectTrans.SetParent(param.parentRectTrans);
                    }

                    // 4. Text Node  - Node Type
                    if (nodeType == FigmaNodeType.Text)
                    {
                        rectTrans = CreateLabel(gameObj, param.node, param.parentRectTrans);
                    }
                    else
                    {
                        // 5. Empty Transform Node  - Node Type
                    }
                }
                indexScript = AttachIndexScript(gameObj, param.node["id"], param.fileId, awsImageUrl, param.nodeIdTree, param.figmaSettings);

                if (param.node.HasKey("clipsContent") && param.node["clipsContent"].AsBool == true)
                {
                    /*                    Image imageComp = gameObj.GetComponent<Image>();
                                        if (imageComp == null)
                                        {
                                            imageComp = gameObj.AddComponent<Image>();
                                        }*/
                    
/*                    if (! param.node.HasKey("fills"))
                    {
                        ProtokitUIPanel uiPanel = gameObj.GetOrAddComponent<ProtokitUIPanel>();
                    }*/
                    UnityEngine.UI.Mask maskComp = gameObj.GetOrAddComponent<UnityEngine.UI.Mask>();
                }

#if OCUI
                if (scrollMode != ScrollMode.NoScroll)
                {
                    CreateScrollView(gameObj, param.parentRectTrans, param.node, scrollMode);
                }
#endif

                // SETTING SIZE AND ALIGNMENT SETTINGS --------------------------------------------
                if (rectTrans != null)
                {
                    SetSizeAndPosition(node: param.node, parentNode: param.parentNode, rectTrans: rectTrans, parentRectTrans: param.parentRectTrans,
                        nodeType: nodeType, canvasTrans: param.canvasTrans, scrollMode: scrollMode, ignoreBranch: ignoreBranch, figmaSettings: param.figmaSettings);
                }

#if OCUI
                if (childNodes != null
                    && (param.node["type"] == "VARIANT_COMPONENT" || param.node["type"] == "COMPONENT_SET")
                    && childNodes.Count >= 2
                    && childNodes[0]["name"].ToString().Contains("="))
                {
                    // We ignoreBranch iteration because we are creating all the child node inside SetupInteractiveElements()
                    ignoreBranch = true;
                    SetupInteractiveElement(param: param, childNodes: childNodes, node: param.node, fileId: param.fileId, baseGameObj: gameObj, figmaSettings: param.figmaSettings);
                }

                if (StateBaseNodeInfoAndGameObj.ContainsKey(param.node["id"]) && StateBaseNodeInfoAndGameObj[param.node["id"]].gameObj == null)
                {
                    StateBaseNodeInfoAndGameObj[param.node["id"]].gameObj = gameObj;
                    StateBaseNodeInfoAndGameObj[param.node["id"]].node = param.node;
                }

                if (StateNodeInfoDict.ContainsKey(param.node["id"]))
                {
                    StateNodeInfoDict[param.node["id"]].GameObj = gameObj;
                    // Do not update BaseNode here
                    //StateNodeInfoDict[node["id"]].BaseNode = node;
                }
#endif

                if (ignoreBranch == false && rectTrans != null && childNodes != null)
                {
                    for (int i = 0; i < childNodes.Count; i++)
                    {
                        if (inset) param.level++;
                        ParamGenerateHierarchy paramChild = new ParamGenerateHierarchy(fileId: param.fileId, parentRectTrans: rectTrans,
                            node: childNodes[i], parentNode: param.node, canvasTrans: param.canvasTrans, level: param.level,
                            param.childIndex = i, sibblingNodes: childNodes,
                            nodeIdTree: param.nodeIdTree + NODEIDTREECONNECTOR + childNodes[i]["id"], figmaSettings: param.figmaSettings);
                        await GenerateHierarchyAndImageMapping(paramChild);
                        if (inset) param.level--;
                    }
                }

                /*            if (param.parentRectTrans?.gameObject.GetComponent<FigmaOCUILayout>())
                            {
                                rootGameObj = gameObj;
                            }*/

                if (scrollMode != ScrollMode.NoScroll)
                {
                    Vector2 size = Calculate2DBoundingBox(gameObj);
                    OCLayoutSize oclayoutSizeComp = gameObj.GetComponent<OCLayoutSize>();

                    if (oclayoutSizeComp != null)
                    {
                        oclayoutSizeComp.SetWidth(size.x);
                        oclayoutSizeComp.SetHeight(size.y);
                    }


                    {
                        Transform scrollViewRootTrans = gameObj.transform.parent.parent;
                        if (scrollViewRootTrans != null)
                        {
                            Transform scrollViewParentTrans = scrollViewRootTrans.parent;

                            if (scrollViewParentTrans != null)
                            {
                                RectTransform scrollViewParentRectTrans = scrollViewParentTrans.GetComponent<RectTransform>();

                                OCInsetAttachData ocinsetAttachData = scrollViewRootTrans.GetComponent<OCInsetAttachData>();
                                ocinsetAttachData.SetPaddingType(OCLayoutPadding.PaddingType.Relative);
                                ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.NegIn);
                                ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.PosIn);
                                Vector2 relativePos = new Vector2(0, 0);
                                relativePos = rectTrans.position - scrollViewParentRectTrans.position;
                                ocinsetAttachData.SetPaddingTop(-relativePos.y);
                                ocinsetAttachData.SetPaddingRight(relativePos.x);
                            }
                        }
                    }
                }
            }
            return (isLayerVisible, gameObj);
        }
        public static JSONNode LastSibblingNode(List<JSONNode> childNodes)
        {
            return childNodes[childNodes.Count - 1];
        }
        public static JSONNode FirstSibblingNode(List<JSONNode> childNodes)
        {
            return childNodes[0];
        }
        public static JSONNode NextSibblingNode(int childIndex, List<JSONNode> childNodes)
        {
            if (childNodes == null || childNodes.Count == 0)
            {
                return null;
            }
            JSONNode nextSibblingNode = null;
            if (childIndex < childNodes.Count - 1)
            {
                nextSibblingNode = childNodes[childIndex + 1];
            }
            return nextSibblingNode;
        }
        public static JSONNode PrevSibblingNode(int childIndex, List<JSONNode> childNodes)
        {
            if (childNodes == null || childNodes.Count == 0)
            {
                return null;
            }
            JSONNode prevSibblinNode = null;
            if (childIndex > 0)
            {
                prevSibblinNode = childNodes[childIndex - 1];
            }
            return prevSibblinNode;
        }
        public static Transform FindCanvasTransform(Transform trans)
        {
            Transform parentTrans = trans.parent;
            Transform canvasTrans = null;
            Canvas canvasComp = null;
            while (parentTrans != null)
            {
                canvasComp = parentTrans.GetComponent<Canvas>();
                if (canvasComp != null)
                {
                    canvasTrans = parentTrans;
                    break;
                }
                parentTrans = parentTrans.parent;
            }
            return canvasTrans;
        }


        public static StateNodeType VariantType(List<JSONNode> childNodes)
        {
            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                string nodeName = childNodes[i]["name"].ToString().Split('=')[1].ToLower();
                if (nodeName.Contains(HOVER_STATE_NAME))
                {
                    return StateNodeType.Button;
                }
                if (nodeName.Contains(ON_STATE_NAME))
                {
                    return StateNodeType.Toggle;
                }
            }
            return default;
        }

        public static void CollectToggleStateInfo(List<JSONNode> childNodes)
        {
            JSONNode onNode = null;
            JSONNode offNode = null;
            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                string nodeName = childNodes[i]["name"].ToString().Split('=')[1].ToLower();

                if (nodeName.Contains(ON_STATE_NAME))
                {
                    onNode = childNodes[i];
                }
                else if (nodeName.Contains(OFF_STATE_NAME))
                {
                    offNode = childNodes[i];
                }
            }


            if (onNode != null && offNode != null)
            {

                if (!StateBaseNodeInfoAndGameObj.ContainsKey(onNode["id"]))
                {
                    StateBaseNodeInfo stateBaseNodeInfo = new StateBaseNodeInfo();
                    stateBaseNodeInfo.stateNodeType = StateNodeType.Toggle;
                    stateBaseNodeInfo.node = onNode;
                    StateBaseNodeInfoAndGameObj.Add(onNode["id"], stateBaseNodeInfo);
                }
                StateNodeInfo stateNodeInfo = new StateNodeInfo();
                stateNodeInfo.NodeId = offNode["id"];
                stateNodeInfo.Node = offNode;
                stateNodeInfo.Level = 1;
                stateNodeInfo.StateType = StateType.Off;
                stateNodeInfo.BaseNode = onNode;
                stateNodeInfo.StateNodeType = StateNodeType.Toggle;


                if (!StateNodeInfoDict.ContainsKey(offNode["id"]))
                {
                    StateNodeInfoDict.Add(offNode["id"], stateNodeInfo);
                }
            }


        }
        public static void CollectButtonStateInfo(List<JSONNode> childNodes)
        {
            // If node is a VARIANT group
            JSONNode baseNode = null;
            JSONNode hoverNode = null;
            JSONNode pressedNode = null;
            JSONNode activeNode = null;
            List<JSONNode> otherstates = new List<JSONNode>();

            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                string nodeName = childNodes[i]["name"].ToString().Split('=')[1].ToLower();

                // Set state 
                if (nodeName.Contains(DEFAULT_STATE_NAME) || nodeName.Contains(NORMAL_STATE_NAME))
                {
                    baseNode = childNodes[i];
                }
                else if (nodeName.Contains(HOVER_STATE_NAME))
                {
                    hoverNode = childNodes[i];
                }
                else if (nodeName.Contains(PRESS_STATE_NAME) || nodeName.Contains(CLICK_STATE_NAME))
                {
                    // intentionally excluded "ed" of press as above condition
                    // will include: press, pressed, click, clicked
                    pressedNode = childNodes[i];
                }
                else if (nodeName.Contains(ACTIVE_STATE_NAME))
                {
                    activeNode = childNodes[i];
                }
                else if (nodeName.Contains("disable"))
                {
                    otherstates.Add(childNodes[i]);
                }
            }

            // Node group will be recognized as "StateNode" group only if atleast
            // Hover state exists.

            // Hover node setting
            if (IsVisible(hoverNode))
            {
                if (!StateBaseNodeInfoAndGameObj.ContainsKey(baseNode["id"]))
                {
                    StateBaseNodeInfo stateBaseNodeInfo = new StateBaseNodeInfo();
                    stateBaseNodeInfo.stateNodeType = StateNodeType.Button;
                    StateBaseNodeInfoAndGameObj.Add(baseNode["id"], stateBaseNodeInfo);
                }
                StateNodeInfo stateNodeInfo = new StateNodeInfo();
                stateNodeInfo.NodeId = hoverNode["id"];
                stateNodeInfo.Node = hoverNode;
                stateNodeInfo.Level = 1;
                stateNodeInfo.StateType = StateType.Hover;
                stateNodeInfo.BaseNode = baseNode;
                stateNodeInfo.StateNodeType = StateNodeType.Button;


                if (!StateNodeInfoDict.ContainsKey(hoverNode["id"]))
                {
                    StateNodeInfoDict.Add(hoverNode["id"], stateNodeInfo);
                }

                // Pressed node setting
                if (IsVisible(pressedNode))
                {
                    stateNodeInfo = new StateNodeInfo();
                    stateNodeInfo.Level = 2;
                    stateNodeInfo.BaseNode = baseNode;
                    stateNodeInfo.NodeId = pressedNode["id"];
                    stateNodeInfo.Node = pressedNode;
                    stateNodeInfo.StateType = StateType.Click;
                    stateNodeInfo.StateNodeType = StateNodeType.Button;

                    if (!StateNodeInfoDict.ContainsKey(pressedNode["id"]))
                    {
                        StateNodeInfoDict.Add(pressedNode["id"], stateNodeInfo);
                    }
                }

                if (IsVisible(activeNode))
                {
                    stateNodeInfo = new StateNodeInfo();
                    stateNodeInfo.Level = 3;
                    stateNodeInfo.BaseNode = baseNode;
                    stateNodeInfo.NodeId = activeNode["id"];
                    stateNodeInfo.Node = activeNode;
                    stateNodeInfo.StateType = StateType.Active;
                    stateNodeInfo.StateNodeType = StateNodeType.Button;

                    if (!StateNodeInfoDict.ContainsKey(activeNode["id"]))
                    {
                        StateNodeInfoDict.Add(activeNode["id"], stateNodeInfo);
                    }
                }
                if (otherstates.Count > 0)
                {
                    for (int i = 0, count = otherstates.Count; i < count; i++)
                    {
                        stateNodeInfo = new StateNodeInfo();
                        stateNodeInfo.Level = 3;
                        stateNodeInfo.BaseNode = baseNode;
                        stateNodeInfo.NodeId = otherstates[i]["id"];
                        stateNodeInfo.Node = otherstates[i];
                        stateNodeInfo.StateType = StateType.Other;
                        stateNodeInfo.StateNodeType = StateNodeType.Button;

                        if (!StateNodeInfoDict.ContainsKey(otherstates[i]["id"]))
                        {
                            StateNodeInfoDict.Add(otherstates[i]["id"], stateNodeInfo);
                        }
                    }
                }
            }
        }
#if UNITY_EDITOR
        public static SM.StateMachineDefinition SetupStateMachineDefinition(List<JSONNode> childNodes, string fileId, string nodeId)
        {
            /// This function creates a StateMachine Definition if, additional states are required (which is identified based on the
            /// names of children nodes). If any child other than NORMAL, HOVER & PRESS exists then a new StateMachineDefinition 
            /// will be created in the Editor mode.

            
            string stateMachineDefPath = Path.Combine("Assets", DTUtils.FIGMAUNITY_ASSETS_DIR, fileId);
            string fileName = nodeId.Replace(":", "_") + ".asset";
            List<string> stateNames = new List<string>();

            // Add a state for each childNode which will enable and disable
            // a gameobject/child object based on active state using StateMachineEnableDisable component.
            for (int i = 0, count = childNodes.Count; i < count; i++)
            {
                string stateName = FindStateNameBasedOnGameObjName(childNodes[i]["name"]);
                stateNames.Add(stateName);

            }

            // If states are with in Normal, Hover, Click and Active states then we can using existing StateMachinDefinition
            // We only need to create a new SM Definition when there are any additional states such as Disable or any special state
            // When we create a new SM Definition then we add a state for each child gamobject.

            SM.StateMachineDefinition smDef = null;
            string[] ordinaryStates = { NORMAL_STATE_NAME, HOVER_STATE_NAME, CLICK_STATE_NAME, ACTIVE_STATE_NAME, ON_STATE_NAME, OFF_STATE_NAME };
            var result = stateNames.All(state => ordinaryStates.Contains(state));
            if (!result)
            {
                smDef = CreateStateMachineDefinition(stateMachineDefPath, fileName);
                for (int i = 0, count = stateNames.Count; i < count; i++)
                {
                    smDef.AddState(stateNames[i]);
                }
            }

            return smDef;
        }


        public static SM.StateMachineDefinition CreateStateMachineDefinition(string dirPath, string fileName)
        {
            // To open save menu
            // string path = EditorUtility.SaveFilePanelInProject("Save New Asset File", "New Asset File", "asset", "");

            SM.StateMachineDefinition smDef = null;

            if (!dirPath.StartsWith("Assets"))
            {
                dirPath = Path.Combine("Assets", dirPath);
            }

            if (!Directory.Exists(dirPath))
            {
                Directory.CreateDirectory(dirPath);
            }
            fileName = fileName.Replace(":", "_");
            string filePath = Path.Combine(dirPath, fileName + ".asset");
            string absoluteFilePath = filePath.StartsWith("Assets") ? Path.Combine(Application.dataPath, filePath.Substring(7)) : Path.Combine(Application.dataPath, filePath);

            if (File.Exists(absoluteFilePath))
            {
                AssetDatabase.DeleteAsset(filePath);
            }

            smDef = ScriptableObject.CreateInstance<SM.StateMachineDefinition>();
            AssetDatabase.CreateAsset(smDef, filePath);
            AssetDatabase.SaveAssets();
            DTUtils.SaveAssetAtPath(dirPath, fileName, smDef);
            return smDef;
        }
#endif
        public static void ApplyRoundedCorners(JSONNode node, ProtokitUIPanel uiPanelScript)
        {
            if (node.HasKey("rectangleCornerRadii") && !node["rectangleCornerRadii"].AsArray.ToString().Contains("[0,0,0,0]"))
            {
                JSONArray cornerRadius = node["rectangleCornerRadii"].AsArray;
                uiPanelScript.RadiusTL = (cornerRadius[0].AsFloat).AsPixels();
                uiPanelScript.RadiusTR = (cornerRadius[1].AsFloat).AsPixels();
                uiPanelScript.RadiusBR = (cornerRadius[2].AsFloat).AsPixels();
                uiPanelScript.RadiusBL = (cornerRadius[3].AsFloat).AsPixels();
            }
            else if (node.HasKey("cornerRadius"))
            {
                int cornerRadius = node["cornerRadius"].AsInt;

                uiPanelScript.Radius = (cornerRadius).AsPixels();
            }
        }

        public static float FindMaxFillOpacity(JSONNode node)
        {
            // This function find the maxOpacity value in the fills.
            // If node does not have any fills or any of the fills have image/imageRef
            // then it will return -1.0f.


            if (!node.HasKey("fills") || node["fills"].AsArray.Count < 1)
            {
                return -1.0f;
            }

            JSONArray fills = node["fills"].AsArray;

            float maxOpacity = 0;
            JSONNode tempColor = default;

            if (node.HasKey("opacity"))
            {
                maxOpacity = node["opacity"].AsFloat;
            }

            for (int i = 0, count = fills.Count; i < count; i++)
            {
                JSONNode fillNode = node["fills"][i];
                if (fillNode.HasKey("imageRef"))
                {
                    return -1.0f;
                }
                if (fillNode.HasKey("color"))
                {
                    tempColor = fillNode["color"];

                    if (tempColor.HasKey("a"))
                    {
                        if (tempColor["a"].AsFloat > maxOpacity)
                        {
                            maxOpacity = tempColor["a"].AsFloat;
                        }
                    }
                }
                if (fillNode.HasKey("type") && fillNode["type"].ToString().Contains("GRADIENT"))
                {
                    // If the fill type is gradient then we will consider it not a transparent layer.
                    maxOpacity = 1;
                }
            }



            return maxOpacity;
        }

        public static Color FindFillColor(JSONNode node, JSONNode parentNode)
        {
            JSONNode fillColorVal = null;
            Color fillColor = new Color(0.0f, 0.0f, 0.0f, 1.0f);
            if (node["fills"][0].HasKey("color"))
            {
                fillColorVal = node["fills"][0]["color"];
            }
            else if (node["fills"][1].HasKey("color"))
            {
                fillColorVal = node["fills"][1]["color"];
            }

            if (fillColorVal != null)
            {
                //hasColor = true;
                // Figma sometimes stores (0,0,0,0) value as color for an image even if it is fully opaque
                if (fillColorVal["r"] == 0 && fillColorVal["g"] == 0 && fillColorVal["b"] == 0 && fillColorVal["a"] == 0)
                {
                    fillColor = Color.white;
                }
                else
                {
                    float opacity = 1;
                    if (fillColorVal.HasKey("a"))
                    {
                        if (fillColorVal["a"].AsFloat < opacity)
                        {
                            opacity = fillColorVal["a"].AsFloat;
                        }
                    }
                    if (node["fills"][0].HasKey("opacity"))
                    {
                        if (node["fills"][0]["opacity"].AsFloat < opacity)
                        {
                            opacity = node["fills"][0]["opacity"].AsFloat;
                        }
                    }
                    if (node.HasKey("opacity") && node["opacity"].AsFloat < opacity)
                    {
                        opacity = node["opacity"].AsFloat;
                    }

                    // Sometimes the opacity is set for a group node to set
                    // opacity value of all the child nodes, in which case
                    // we will compare the parent opacity value as well.
                    if (parentNode != null && parentNode.HasKey("opacity") && parentNode["opacity"].AsFloat < opacity)
                    {
                        opacity = parentNode["opacity"].AsFloat;
                    }


                    fillColor.a = opacity;
                    if (fillColorVal["r"].AsFloat > 0)
                    {
                        fillColor.r = fillColorVal["r"].AsFloat;
                    }
                    if (fillColorVal["g"].AsFloat > 0)
                    {
                        fillColor.g = fillColorVal["g"].AsFloat;
                    }
                    if (fillColorVal["b"].AsFloat > 0)
                    {
                        fillColor.b = fillColorVal["b"].AsFloat;
                    }
                }
            }
            return fillColor;
        }

#if OCUI
        private static GameObject CreateScrollView(GameObject gameObj, RectTransform parentRectTrans, JSONNode node, ScrollMode scrollMode)
        {
            if (gameObj == null)
            {
                return null;
            }

            RectTransform rect = null;
            GameObject scrollViewGameObj = null;
            OCLayoutStack oclayoutStackSizeComp = null;
            OCSizeAttachData oclayoutStackSizeAttachData = null;
            GameObject scrollViewPrefabFromLib = Resources.Load(DTUtils.OC_SCROLLVIEW_NAME) as GameObject;

            // 0 - no scrollings , 1 = top to bottom, 2 = left to right
            // isScrollView is only true when it is great than 0 and if it is not 1 then it is 2.

            if (scrollViewPrefabFromLib)
            {
                scrollViewGameObj = GameObject.Instantiate(scrollViewPrefabFromLib);
                scrollViewGameObj.name = node["name"] + "_%ScrollView";
                Transform scrollViewChildTrans = scrollViewGameObj.transform.Find("ScrollView");

                if (scrollViewChildTrans != null)
                {
                    gameObj.transform.SetParent(scrollViewChildTrans);
                    scrollViewGameObj.CopyPasteComponent<ProtokitUIPanel>(gameObj);

                    if (parentRectTrans != null)
                    {
                        scrollViewGameObj.transform.SetParent(parentRectTrans.transform);
                    }
                    oclayoutStackSizeComp = scrollViewChildTrans.GetComponent<OCLayoutStack>();
                    oclayoutStackSizeAttachData = oclayoutStackSizeComp?.GetAttachData<OCSizeAttachData>();

                    OCLayoutSize oclayoutSizeComp = scrollViewGameObj.GetComponent<OCLayoutSize>();
                    if (oclayoutSizeComp != null)
                    {
                        oclayoutSizeComp.SetWidthMode(OCLayoutSize.SizeMode.Override);
                        oclayoutSizeComp.SetHeightMode(OCLayoutSize.SizeMode.Override);

                        if (node.HasKey("absoluteBoundingBox") && node["absoluteBoundingBox"] != null)
                        {
                            oclayoutSizeComp.SetWidth(node["absoluteBoundingBox"]["width"].AsFloat);
                            oclayoutSizeComp.SetHeight(node["absoluteBoundingBox"]["height"].AsFloat);
                        }
                    }

#if UNITY_EDITOR
                    Undo.RecordObject(scrollViewGameObj, "Scroll View");
#endif
                }
                else
                {
                    // If "ScrollView" gameobject is not found inside ScrollView Prefab 
                    // then just destroy instantiated prefab and come out of the function
                    GameObject.DestroyImmediate(scrollViewGameObj);
                }
                switch (scrollMode)
                {
                    //TODO : Right bounding box of all the children and then set the padding based on max bound (instead of 100)
                    case ScrollMode.TopToBottom:
                        oclayoutStackSizeComp.Direction = OCLayoutStack.StackDirection.TopToBottom;
                        //oclayoutStackSizeAttachData.SetPaddingBottom(100);
                        break;

                    case ScrollMode.LeftToRight:
                        oclayoutStackSizeComp.Direction = OCLayoutStack.StackDirection.LeftToRight;
                        //oclayoutStackSizeAttachData.SetPaddingRight(100);
                        break;
                }


            }
            return scrollViewGameObj;

        }

#if OCUI
        private static Vector2 Calculate2DBoundingBox(GameObject gameObj)
        {
            float maxHeight = 0;
            float currentHeight = 0;
            float currentHeightWithPadding = 0;
            float maxWidth = 0;
            float currentWidth = 0;
            float currentWidthWithPadding = 0;
            /*            Vector3 max = Vector3.zero;
                        Vector3 min = Vector3.zero;
                        Vector3 currentMax = Vector3.zero;
                        Vector3 currentMin = Vector3.zero;
            */
            Transform trans = gameObj.transform;
            OCLayoutSize oclayoutSizeComp = gameObj.GetComponent<OCLayoutSize>();

            if (oclayoutSizeComp != null)
            {
                maxHeight = oclayoutSizeComp.Height.Size.RawValue;
                maxWidth = oclayoutSizeComp.Width.Size.RawValue;
            }

            for (int i = 0, count = trans.childCount; i < count; i++)
            {
                Transform child = trans.GetChild(i);

                oclayoutSizeComp = child.GetComponent<OCLayoutSize>();
                if (oclayoutSizeComp != null)
                {
                    /*                    currentMax = oclayoutSizeComp.CurrentMax;
                                        max.x = currentMax.x > max.x ? currentMax.x : max.x;
                                        max.y = currentMax.y > max.y ? currentMax.y : max.y;
                                        max.z = currentMax.z > max.z ? currentMax.z : max.z;

                                        currentMin = oclayoutSizeComp.CurrentMin;
                                        min.x = currentMax.x < min.x ? currentMin.x : min.x;
                                        min.y = currentMax.y < min.y ? currentMin.y : min.y;
                                        min.z = currentMax.z < min.z ? currentMin.z : min.z;*/
                    OCInsetAttachData ocinsetAttachData = child.GetComponent<OCInsetAttachData>();

                    currentHeight = oclayoutSizeComp.Height.Size.RawValue;
                    currentHeightWithPadding = currentHeight - ocinsetAttachData.GetYOffset().RawValue;

                    currentWidth = oclayoutSizeComp.Width.Size.RawValue;
                    currentWidthWithPadding = currentWidth + ocinsetAttachData.GetXOffset().RawValue;

                    maxHeight = currentHeightWithPadding > maxHeight ? currentHeightWithPadding : maxHeight;
                    maxWidth = currentWidthWithPadding > maxWidth ? currentWidthWithPadding : maxWidth;
                }
            }
            return new Vector2(maxWidth, maxHeight);
            //return new Vector4(min.x, min.y, max.x, max.y);
        }
#endif
        public static T CopyPasteComponent<T>(this GameObject targetGameObj, GameObject sourceGameObj) where T : Component
        {
            T sourceComp = sourceGameObj.GetComponent<T>();
            if (sourceComp == null)
            {
                return null;
            }
            T targetComp = targetGameObj.GetComponent<T>();
            if (targetComp == null)
            {
                targetComp = targetGameObj.AddComponent<T>();
            }
            System.Type compType = sourceComp.GetType();

            System.Reflection.FieldInfo[] fields = compType.GetFields();
            foreach (System.Reflection.FieldInfo field in fields)
            {
                field.SetValue(targetComp, field.GetValue(sourceComp));
            }

            System.Reflection.PropertyInfo[] properties = compType.GetProperties();
            foreach (var property in properties)
            {
                if (!property.CanWrite || property.Name == "name")
                {
                    continue;
                }
                //SerializedObject.CopyFromSerializedProperty
                property.SetValue(targetComp, property.GetValue(sourceComp, null), null);
            }

            return targetComp;
        }


        private static IEnumerator DestroyComp<T>(T comp) where T : UnityEngine.Object
        {
            UnityEngine.Object.DestroyImmediate(comp);
            yield return null;

        }


        public static (GameObject, ProtokitUIPanel, RectTransform) CreateImage(GameObject gameObj, RectTransform parentRectTrans, JSONNode selfNode, JSONNode imageNode, JSONNode imageColorNode, int level, bool isBranchIgnored)
        {
            if (gameObj == null)
            {
                gameObj = DTUtils.InstantiateImageCard(selfNode["name"], parentRectTrans.transform, imageNode, level);
            }
            gameObj.name = selfNode["name"];
            ProtokitUIPanel uiPanelScript = gameObj.GetComponent<ProtokitUIPanel>();
            if (!isBranchIgnored)
            {
                SetImageColor(uiPanelScript, imageColorNode);
            }


            if (parentRectTrans != null)
            {
                gameObj.transform.SetParent(parentRectTrans.transform);
            }
            RectTransform rectTrans = gameObj.GetComponent<RectTransform>();

            if (rectTrans == null)
            {
                rectTrans = gameObj.AddComponent<RectTransform>();
            }

            return (gameObj, uiPanelScript, rectTrans);
        }
#else
        public static (GameObject, RawImage, RectTransform) CreateImage(GameObject gameObj, RectTransform parentRectTrans, JSONNode selfNode, JSONNode imageNode, JSONNode imageColorNode,  int level)
        {
            gameObj = new GameObject(selfNode["name"]);
            RawImage rawImageComp = gameObj.AddComponent<RawImage>();

            //Read Last child's color fill
            SetImageColor(rawImageComp, imageColorNode);

            if (parentRectTrans != null)
            {
                gameObj.transform.SetParent(parentRectTrans.transform);
            }
            RectTransform rectTrans = gameObj.GetComponent<RectTransform>();

            if (rectTrans == null)
            {
                rectTrans = gameObj.AddComponent<RectTransform>();
            }

            return (gameObj, rawImageComp, rectTrans);
        }
#endif

        public static RectTransform CreateLabel(GameObject labelObj, JSONNode node, RectTransform parent)
        {
            if (labelObj == null || labelObj.GetComponent<RawImage>() != null)
            {
                labelObj = new GameObject(node["name"]);
            }

            RectTransform rectTrans = null;
            rectTrans = labelObj.GetComponent<RectTransform>();
            if (rectTrans == null)
            {
                rectTrans = labelObj.AddComponent<RectTransform>();
            }

            string fontName = node["style"]["fontPostScriptName"];
            if (DTUtils.TMPFontList == null || string.IsNullOrEmpty(fontName) || !DTUtils.TMPFontList.ContainsKey(fontName))
            {
                fontName = DTUtils.DEFAULT_FONTNAME;
            }

            TMP_FontAsset tmpFont = null;
            if (DTUtils.TMPFontList != null && DTUtils.TMPFontList.ContainsKey(fontName))
            {
                tmpFont = DTUtils.TMPFontList[fontName];
            }

            // assign which ever is lower - opacity or color_alpha;
            float opacity = node["fills"][0]["color"]["a"].AsFloat;

            if (node["fills"][0].HasKey("opacity") && node["fills"][0]["opacity"] != null && node["fills"][0]["opacity"] < opacity)
            {
                opacity = node["fills"][0]["opacity"].AsFloat;
            }
            Color backColor = new Color(
                                        node["fills"][0]["color"]["r"],
                                        node["fills"][0]["color"]["g"],
                                        node["fills"][0]["color"]["b"],
                                        opacity);

#if OCUI
            OCText textComp = labelObj.GetComponent<OCText>();
            if (textComp == null)
            {
                textComp = labelObj.AddComponent<OCText>();
            }
#else

            TextMeshProUGUI textComp = labelObj.GetComponent<TextMeshProUGUI>();
            if (textComp == null)
            {
                textComp = labelObj.AddComponent<TextMeshProUGUI>();
            }
#endif
            if (tmpFont)
            {
                textComp.font = tmpFont;
            }

            textComp.text = node["characters"].Value;
            textComp.fontSize = (node["style"]["fontSize"].AsFloat / DTUtils.FIGMA_TO_TMPUI_FONTSIZE_FACTOR).AsPixels();

            textComp.alignment = DTUtils.FigmaTMPAlignment(node);
            textComp.color = backColor;
            textComp.enableWordWrapping = true;
            textComp.overflowMode = TextOverflowModes.Truncate;

            RectTransform rect = DTUtils.SetRectTransformAnchor(labelObj.GetComponent<RectTransform>());
            rect.sizeDelta = new Vector2(
                node["absoluteBoundingBox"]["width"].AsFloat,
                node["absoluteBoundingBox"]["height"].AsFloat);

            // Text Mesh Pro needs ~2x2 pixels bigger size
            rect.sizeDelta += new Vector2(2, 2);

            if (parent)
            {
                labelObj.transform.SetParent(parent.transform);
            }

            //// Text created by Text mesh pro is offset by ~2 pixels if vertical alignment is top or bottom
            //if (metadata["VAlignment"].Value == "top") {
            //    newPos.y -= 2;
            //}

            //if (metadata["VAlignment"].Value == "bottom") {
            //    newPos.y += 2;
            //}

            //rect.anchoredPosition3D = newPos;
            return labelObj.GetComponent<RectTransform>();
        }

        public static Dictionary<string, TMP_FontAsset> FindTMProFontsInProject()
        {
            Dictionary<string, TMP_FontAsset> tmpFontAssetList = new Dictionary<string, TMP_FontAsset>();
#if UNITY_EDITOR
            string[] assets = AssetDatabase.FindAssets("*", DTUtils.fontFolders);
            for (int i = 0; i < assets.Length; i++)
            {
                string assetPath = AssetDatabase.GUIDToAssetPath(assets[i]);
                TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(assetPath);

                if (fontAsset)
                {
                    string fontName = fontAsset.name;
                    fontName = fontName.Split(' ')[0];

                    if (!tmpFontAssetList.ContainsKey(fontName))
                    {
                        tmpFontAssetList.Add(fontName, fontAsset);
                    }
                }
            }
            return tmpFontAssetList;

#else
            TMP_FontAsset[] assets = Resources.LoadAll<TMP_FontAsset>("Fonts");
            for (int i = 0; i < assets.Length; i++)
            {
                TMP_FontAsset fontAsset = assets[i];

                if (fontAsset)
                {
                    string fontName = fontAsset.name;
                    fontName = fontName.Split(' ')[0];

                    if (!tmpFontAssetList.ContainsKey(fontName))
                    {
                        tmpFontAssetList.Add(fontName, fontAsset);
                    }
                }
            }
            return tmpFontAssetList;
#endif

        }

#if OCUI
        public static void SetOCLayoutComp(GameObject gameObj, RectTransform rectTrans, RectTransform parentRectTrans, Vector2 size, ScrollMode? scrollMode, Vector3 relativePosition,
            FigmaSettings figmaSettings, StackDirection stackDirection = StackDirection.None, StackXAlignment stackXAlign = StackXAlignment.Left, StackYAlignment stackYAlign = StackYAlignment.Top,
            float spacing = 0, float[] padding_top_left_bot_right = null, bool ignoreBranch = false)
        {

            OCLayoutStack parentLayoutStackScript = gameObj.transform.parent.GetComponent<OCLayoutStack>();
            if (figmaSettings.turnOnAutoLayout == false || stackDirection == StackDirection.None || ignoreBranch == true)
            {
                OCLayoutSize layoutSizeScript = gameObj.GetComponent<OCLayoutSize>();
                if (layoutSizeScript == null)
                {
                    layoutSizeScript = gameObj.AddComponent<OCLayoutSize>();
                }
                if (layoutSizeScript)
                {
                    layoutSizeScript.SetSize2D(size);
                    layoutSizeScript.enabled = true;
                    OCSizeAttachData ocsizeAttachData = layoutSizeScript.GetAttachData<OCSizeAttachData>();
                    OCInsetAttachData ocinsetAttachData = gameObj.GetComponent<OCInsetAttachData>();

                    //OCLayoutStack parentLayoutStackScript = gameObj.transform.parent.GetComponent<OCLayoutStack>();
                    if (parentLayoutStackScript != null)
                    {
                        // If parent has layout stack component attached then set relative positions
                        // which will respect layoutstack spacing and directiondiv
                        ocinsetAttachData.SetPaddingType(OCLayoutPadding.PaddingType.Relative);
                        ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.NegIn);
                        ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.PosIn);
                    }
                    else
                    {
                        if (ocinsetAttachData != null)
                        {
                            ocinsetAttachData.SetPaddingType(OCLayoutPadding.PaddingType.Absolute);
                            ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.NegIn);
                            ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.PosIn);
                            ocinsetAttachData.SetXPivot(0);
                            ocinsetAttachData.SetYPivot(1);
                            Vector2 relativePos = new Vector2(0, 0);
                            relativePos = rectTrans.position - parentRectTrans.position;
                            ocinsetAttachData.SetXOffset(relativePos.x);
                            ocinsetAttachData.SetYOffset(relativePos.y);
                        }
                    }
                }
            }
            else
            {
                OCLayoutStack layoutStackScript = gameObj.GetComponent<OCLayoutStack>();
                OCLayoutSize layoutSizeScript = gameObj.GetComponent<OCLayoutSize>();
                if (layoutSizeScript != null)
                {
                    UnityEngine.Object.DestroyImmediate(layoutSizeScript);
                }

                if (layoutStackScript == null)
                {
                    layoutStackScript = gameObj.AddComponent<OCLayoutStack>();
                }
                if (layoutStackScript != null)
                {
                    if (stackDirection == StackDirection.Horizontal)
                    {
                        layoutStackScript.Direction = OCLayoutStack.StackDirection.LeftToRight;
                    }
                    else if (stackDirection == StackDirection.Vertical)
                    {
                        layoutStackScript.Direction = OCLayoutStack.StackDirection.TopToBottom;
                    }
                    layoutStackScript.SetSpacing(spacing);
                    layoutStackScript.enabled = true;
                    OCStackAttachData ocstackAttachData = layoutStackScript.GetAttachData<OCStackAttachData>();
                    OCInsetAttachData ocinsetAttachData = gameObj.GetComponent<OCInsetAttachData>();

                    if (ocinsetAttachData != null)
                    {
                        Vector2 relativePos = rectTrans.position - parentRectTrans.position;

                        // -------------------------------------------------------------------
                        ocinsetAttachData.SetPaddingType(OCLayoutPadding.PaddingType.Relative);
                        ocinsetAttachData.SetPaddingTop(padding_top_left_bot_right[0]);
                        ocinsetAttachData.SetPaddingLeft(padding_top_left_bot_right[1]);
                        ocinsetAttachData.SetPaddingBottom(padding_top_left_bot_right[2]);
                        ocinsetAttachData.SetPaddingRight(padding_top_left_bot_right[3]);

                        if (parentLayoutStackScript == null)
                        {
                            if (stackDirection == StackDirection.Horizontal || stackDirection == StackDirection.Vertical)
                            {
                                ocinsetAttachData.SetPaddingLeft(ocinsetAttachData.GetPaddingLeft() + relativePos.x);
                                ocinsetAttachData.SetPaddingTop(ocinsetAttachData.GetPaddingTop() - relativePos.y);
                            }
                        }
                        else
                        {
                            if (parentLayoutStackScript.Direction != OCLayoutStack.StackDirection.TopToBottom)
                            {
                                // In this case we negate Y-pos as Size layout 
                                // is automatically setting the padding from the top.
                                ocinsetAttachData.SetPaddingTop(ocinsetAttachData.GetPaddingTop() - relativePos.y);
                            }
                            if (parentLayoutStackScript.Direction != OCLayoutStack.StackDirection.LeftToRight)
                            {
                                ocinsetAttachData.SetPaddingLeft(ocinsetAttachData.GetPaddingLeft() + relativePos.x);
                            }
                        }

                       
                        if (stackXAlign == StackXAlignment.None)
                        {
                            // If X-alignment is none then Y-alignment will also be none
                            if (parentLayoutStackScript == null)
                            {
                                ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.NegIn);
                                ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.PosIn);
                            }
                            else
                            {
                                ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.Center);
                                ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.Center);
                            }
                        }
                        else
                        {
                            // TODO: This functionality is not tested yet. This can be tested once OCLayoutStack compoenent
                            //       has a capability of setting size as well.
                            switch (stackXAlign)
                            {
                                case StackXAlignment.Left:
                                    ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.NegIn);
                                    break;
                                case StackXAlignment.Center:
                                    ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.Center);
                                    break;
                                case StackXAlignment.Right:
                                    ocinsetAttachData.SetXAlignment(OCLayoutPadding.Alignment.PosIn);
                                    break;
                            }
                            switch (stackYAlign)
                            {
                                case StackYAlignment.Top:
                                    ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.PosIn);
                                    break;
                                case StackYAlignment.Center:
                                    ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.Center);
                                    break;
                                case StackYAlignment.Bottom:
                                    ocinsetAttachData.SetYAlignment(OCLayoutPadding.Alignment.NegIn);
                                    break;
                            }
                            //-----------------------------------------------------------------------
                        }

                    }
                }
            }
        }

        public static float[] ReadPaddingFromJSON(JSONNode node)
        {
            float[] padding_top_left_bot_right = { 0, 0, 0, 0 };
            if(node != null)
            {
                if (node.HasKey("paddingTop") && !String.IsNullOrEmpty(node["paddingTop"].ToString()))
                {
                    padding_top_left_bot_right[0] = node["paddingTop"].AsFloat;
                }
                if (node.HasKey("paddingLeft") && !String.IsNullOrEmpty(node["paddingLeft"].ToString()))
                {
                    padding_top_left_bot_right[1] = node["paddingLeft"].AsFloat;
                }
                if (node.HasKey("paddingBottom") && !String.IsNullOrEmpty(node["paddingBottom"].ToString()))
                {
                    padding_top_left_bot_right[2] = node["paddingBottom"].AsFloat;
                }
                if (node.HasKey("paddingRight") && !String.IsNullOrEmpty(node["paddingRight"].ToString()))
                {
                    padding_top_left_bot_right[3] = node["paddingRight"].AsFloat;
                }
            }

            return padding_top_left_bot_right;
        }

        public static StackDirection ReadStackDirectionFromJSON(JSONNode node)
        {
            StackDirection stackDirection = StackDirection.None;
            List<JSONNode> childNodes = FindChildNodes(node); // No need of adding layoutStack component when there is only one child or no child.
            if (node.HasKey("layoutMode") && !String.IsNullOrEmpty(node["layoutMode"].ToString()) && childNodes != null && childNodes.Count > 1)
            {
                if (node["layoutMode"].ToString().ToLower() == "\"horizontal\"")
                {
                    stackDirection = StackDirection.Horizontal;
                }
                else if (node["layoutMode"].ToString().ToLower() == "\"vertical\"")
                {
                    stackDirection = StackDirection.Vertical;
                }
            }
            return stackDirection;
        }

        public static float ReadStackSpacingFromJSON(JSONNode node)
        {
            float spacing = 0;
            if (node != null && node.HasKey("itemSpacing") && !String.IsNullOrEmpty(node["itemSpacing"].ToString()))
            {
                spacing = node["itemSpacing"].AsFloat;
            }
            return spacing;
        }

        public static (StackXAlignment, StackYAlignment) ReadStackAlignmentFromJSON(JSONNode node)
        {
            StackXAlignment stackXAlign = StackXAlignment.None;
            StackYAlignment stackYAlign = StackYAlignment.None;
            if (node.HasKey("constraints"))
            {
                if (node["constraints"].HasKey("vertical"))
                {
                    switch (node["constraints"]["vertical"].ToString().ToLower())
                    {
                        case string ver when ver.Contains("top"):
                            stackYAlign = StackYAlignment.Top;
                            break;
                        case string ver when ver.Contains("center"):
                            stackYAlign = StackYAlignment.Center;
                            break;
                        case string ver when ver.Contains("top"):
                            stackYAlign = StackYAlignment.Bottom;
                            break;
                    }
                }
                if (node["constraints"].HasKey("horizontal"))
                {
                    switch (node["constraints"]["horizontal"].ToString().ToLower())
                    {
                        case string hor when hor.Contains("left"):
                            stackXAlign = StackXAlignment.Left;
                            break;
                        case string hor when hor.Contains("center"):
                            stackXAlign = StackXAlignment.Center;
                            break;
                        case string hor when hor.Contains("right"):
                            stackXAlign = StackXAlignment.Right;
                            break;
                    }
                }
            }
            return (stackXAlign, stackYAlign);
        }
#endif

        /*        public static List<KeyValuePair<string, string>> FindFontFilesInProject()
                {
                    List<KeyValuePair<string, string>> fontList = new List<KeyValuePair<string, string>>();
                    List<string> fontPathList = DTUtils.FindFiles(Application.dataPath, "ttf");
                    KeyValuePair<string, string> fontNameAndPath;
                    for (int i = 0; i < fontPathList.Count; i++)
                    {
                        TrueTypeFontImporter fontImporter = AssetImporter.GetAtPath(fontPathList[i]) as TrueTypeFontImporter;
                        fontNameAndPath = new KeyValuePair<string, string>(fontImporter.fontNames[0], fontImporter.assetPath);
                        fontList.Add(fontNameAndPath);
                    }
                    return fontList;
                }*/

        public static void AttachButtonManager(GameObject gameObj)
        {
            FigmaButtonGroup figmaButtonGroup = gameObj.GetComponent<FigmaButtonGroup>();
            if (figmaButtonGroup == null)
            {
                figmaButtonGroup = gameObj.AddComponent<FigmaButtonGroup>();
            }
        }

        public static Dictionary<string, List<FigmaInteractiveElement>> IterateAndCollectButtonSets(GameObject rootGameObj)
        {
            /// This function: 
            /// 1. iterates over the hierarchy and collects FigmaInteractiveElement (both FigmaButton & FigmaToggle) components and it InteractiveGroup tag
            /// 2. Creates a set of Group tags and its FigmaIntactiveElement comp
            ///
            Dictionary<string, List<FigmaInteractiveElement>> groupAndInteractiveElementSets = new Dictionary<string, List<FigmaInteractiveElement>>();

            /// FigmaInteractiveElement will collect both FigmaButton & FigmaToggle 
            /// as both of these classes are inherited from InteractiveElement
            FigmaInteractiveElement[] figmaButtonCollection = rootGameObj.GetComponentsInChildren<FigmaInteractiveElement>();
            List<FigmaInteractiveElement> listFigmaInteractiveElements = null;
            for (int i = 0, count = figmaButtonCollection.Length; i < count; i++)
            {
                string groupName = figmaButtonCollection[i].InteractiveGroupName;

                // We dont consider "Default" tag as a group
                if (groupName != null && groupName.ToLower() != BUTTON_NAME && groupName.ToLower() != ONOFF_NAME)
                {
                    if (groupAndInteractiveElementSets.ContainsKey(groupName))
                    {
                        listFigmaInteractiveElements = groupAndInteractiveElementSets[groupName];
                    }
                    else
                    {
                        listFigmaInteractiveElements = new List<FigmaInteractiveElement>();
                    }
                    listFigmaInteractiveElements.Add(figmaButtonCollection[i]);
                    groupAndInteractiveElementSets[groupName] = listFigmaInteractiveElements;
                }
            }
            return groupAndInteractiveElementSets;
        }
        public static void AttachInteractiveElementGroups(Dictionary<string, List<FigmaInteractiveElement>> groupAndInteractiveElementSets)
        {
            List<FigmaInteractiveElement> listFigmaInteractiveElements = null;
            List<FigmaButton> listFigmaButtons = null;
            List<FigmaToggle> listFigmaToggles = null;

            Dictionary<string, List<FigmaButton>> groupAndButtonSets = new Dictionary<string, List<FigmaButton>>();
            Dictionary<string, List<FigmaToggle>> groupAndToggleSets = new Dictionary<string, List<FigmaToggle>>();

            foreach (var item in groupAndInteractiveElementSets.Keys)
            {
                listFigmaInteractiveElements = groupAndInteractiveElementSets[item];
                if (listFigmaInteractiveElements[0] is FigmaButton)
                {
                    // Converting a list of FigmaInteractiveElements to FigmaButtons
                    listFigmaButtons = listFigmaInteractiveElements.ConvertAll(x => (FigmaButton)x);
                    groupAndButtonSets[item] = listFigmaButtons;
                }
                else if (listFigmaInteractiveElements[0] is FigmaToggle)
                {
                    // Converting a list of FigmaInteractiveElements to FigmaToggles
                    listFigmaToggles = listFigmaInteractiveElements.ConvertAll(x => (FigmaToggle)x);
                    groupAndToggleSets[item] = listFigmaToggles;
                }
            }

            foreach (var item in groupAndButtonSets.Keys)
            {
                listFigmaButtons = groupAndButtonSets[item];
                Transform trans = FindLowestCommonAncestor<FigmaButton>(listFigmaButtons);
                FigmaButtonGroup figmaButtonGroup = trans.GetOrAddComponent<FigmaButtonGroup>();
                for (int i = 0, count = listFigmaButtons.Count; i < count; i++)
                {
                    listFigmaButtons[i].FigmaButtonGroupComp = figmaButtonGroup;
                }
            }
            foreach (var item in groupAndToggleSets.Keys)
            {
                listFigmaToggles = groupAndToggleSets[item];
                Transform trans = FindLowestCommonAncestor<FigmaToggle>(listFigmaToggles);
                FigmaToggleGroup figmaToggleGroup = trans.GetOrAddComponent<FigmaToggleGroup>();
                for (int i = 0, count = listFigmaToggles.Count; i < count; i++)
                {
                    listFigmaToggles[i].FigmaToggleGroupComp = figmaToggleGroup;
                }
            }
        }

        public static Transform FindLowestCommonAncestor<T>(List<T> listFigmaInteractiveElements)
        {
            // Finds lowest commone ancestor of the tree
            // Traverses each branch of the tree from bottom up
            // find firt common node of all the branches
            Transform lowestCommonAncestor = null;
            Transform currentTrans = null;
            List<List<Transform>> branchesOfATree = new List<List<Transform>>();
            List<Transform> bottomUpBranch = null;

            // Step 1: Generate a tree of bottomUp branches nodes for each button.
            for (int i = 0, count = listFigmaInteractiveElements.Count(); i < count; i++)
            {
                currentTrans = (listFigmaInteractiveElements[i] as MonoBehaviour).transform;
                bottomUpBranch = BottomToTopBranch(currentTrans);
                branchesOfATree.Add(bottomUpBranch);
            }

            // Step 2: Find first element in a branch that exists in all branches.
            // As we store bottom up nodes, first one found will be the lowest 
            // common ancestor.

            bottomUpBranch = branchesOfATree[0]; // choose any branch to iterate on
            for (int i = 0, count = bottomUpBranch.Count(); i < count; i++)
            {
                bool elementExistsInAllBranches = true;
                for (int j = 0, jCount = branchesOfATree.Count; j < jCount; j++)
                {
                    if (!branchesOfATree[j].Contains(bottomUpBranch[i]))
                    {
                        elementExistsInAllBranches = false;
                        break;
                    }
                }
                if (elementExistsInAllBranches)
                {
                    lowestCommonAncestor = bottomUpBranch[i];
                    return lowestCommonAncestor;
                }
            }
            return lowestCommonAncestor;
        }

        public static List<Transform> BottomToTopBranch(Transform trans)
        {
            List<Transform> branch = new List<Transform>();
            Transform parentTrans = trans.parent;

            while (parentTrans != null)
            {
                branch.Add(parentTrans);
                parentTrans = parentTrans.parent;
            }
            return branch;
        }


        public static string TrimName(string name)
        {
            for (int i = 0, count = Keywords.Count; i < count; i++)
            {
                name = name.Replace(Keywords[i], "");
            }
            // to remove varient name eg: node = Default, node = Hover
            name = name.Split('=')[0];
            return name;
        }

        public static string Token
        {
            get
            {
#if UNITY_EDITOR
                return EditorPrefs.GetString(FigmaUnitySettings.FIGMA_UNITY_TOKEN);
#else
                
                if (FUBuildData == null)
                {
                    FUBuildData = Resources.Load("FigmaOCUIBuildData") as FigmaOCUIBuildData;
                }
                return FUBuildData.FigmaToken;
#endif
            }
            set
            {
                // We set editorPrefs - so that token can be shared between the projects
                //   ScriptableObject - so that token can go in build for runtime updates
                if (value != null)
                {

                    if (FUBuildData == null)
                    {
                        FUBuildData = Resources.Load("FigmaOCUIBuildData") as FigmaOCUIBuildData;
                    }
                    FUBuildData.FigmaToken = value;
#if UNITY_EDITOR
                    EditorPrefs.SetString(FigmaUnitySettings.FIGMA_UNITY_TOKEN, value);
                    AssetDatabase.Refresh();
                    EditorUtility.SetDirty(FUBuildData);
                    // setting it dirty is necessary otherwise data will not be saved
                    // in next session of Unity or after exiting Play mode
#endif

                }
            }
        }

        public static async Task<bool> IsAuthenticated(string token)
        {
            string url = "https://api.figma.com/v1/me";
            KeyValuePair<bool, JSONNode> results = await FigmaOCUICore.WebRequest(token, url, 0);

            if (results.Value.HasKey("email"))
            {
                User_email = results.Value["email"];
                User_name = results.Value["handle"];
                return true;
            }

            User_email = null;
            User_name = null;
            Debug.Log("Invalid Token");
            return false;
        }
    }
}
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using SimpleJSON;
using System.Threading;
using System.Threading.Tasks;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace FigmaUnity
{
    public class FigmaIndex : MonoBehaviour
    {
        public string NodeId;
        public string FileId;
        public string ImageSrc;
        public bool IgnoreEffects;
        public bool TurnOnAutoLayout;
        public bool ForceFlat;

        [HideInInspector]
        public float TextureScale = 1;
        [HideInInspector]
        public bool StayUpdated = false;
        [HideInInspector]
        public int SecToUpdate = 0;

        // if false only image will be updated 
        // no position, rotation or scale
        [HideInInspector]
        public bool FullNodeUpdate = false;

        [HideInInspector]
        public bool UpdateBranch = false;
        [HideInInspector]
        public Texture2D Texture;
        public string NodeIdTree;
        private Transform canvasTrans;


        public void Awake()
        {
            CheckAndUpdate(SecToUpdate);
        }

        public void CheckAndUpdate(int waitAndRepeat)
        {
            bool result = AsyncCheckAndUpdate(waitAndRepeat).Result;
        }
        public async Task<bool> AsyncCheckAndUpdate(int waitAndRepeat = 0)
        {
            bool result = false;
            if (canvasTrans == null)
            {
                canvasTrans = FigmaOCUICore.FindCanvasTransform(transform);
            }
            
            if (StayUpdated)
            {
                FigmaIndex figmaIndex = transform.GetComponent<FigmaIndex>();
                if (figmaIndex != null && FigmaOCUICore.Token != null)
                {
                    (JSONNode currentNode, JSONNode parentNode) = await FigmaOCUICore.TraverseNodeTreeAndGetJSONNode(figmaIndex.FileId, figmaIndex.NodeIdTree, FigmaOCUICore.Token);
                    //result = await FigmaOCUICore.UpdateNodeAndSetCanvas(canvasTrans, transform.GetComponent<FigmaIndex>(), transform, UpdateBranch, FullNodeUpdate, currentNode, parentNode);
                    result = await FigmaOCUICore.UpdateNode(figmaIndex, transform, UpdateBranch, FullNodeUpdate, currentNode, parentNode, canvasTrans, FigmaOCUICore.CurrentFigmaSettings);
                }
            }

            if (waitAndRepeat > 0)
            {
                await Task.Run(() => Thread.Sleep(waitAndRepeat * 1000) );
                CheckAndUpdate(waitAndRepeat);
            }
            return result;
        }        
    }

#if UNITY_EDITOR
    [CustomEditor(typeof(FigmaIndex), true)]
    [CanEditMultipleObjects]
    public class FigmaIndexEditor : Editor
    {
        FigmaOCUIBuildData FUBuildData;
        FigmaIndex figmaIndex;
        Transform trans;
        Transform canvasTrans;
        SerializedProperty _texture;
        SerializedProperty _textureScale;
        SerializedProperty _stayUpdated;
        SerializedProperty _updateBranch;
        SerializedProperty _fullNodeUpdate;
        SerializedProperty _secToUpdate;
        SerializedProperty _forceFlat;
        SerializedProperty _turnOnAutoLayout;
        SerializedProperty _ignoreEffects;
        bool alwaysUpdateImage = false;
        private FigmaSettings nodeFigmaSettings = new FigmaSettings();

        void OnEnable()
        {
            //updateBranch = true;
            _texture = serializedObject.FindProperty("Texture");
            _textureScale = serializedObject.FindProperty("TextureScale");
            _stayUpdated = serializedObject.FindProperty("StayUpdated");
            _updateBranch = serializedObject.FindProperty("UpdateBranch");
            _fullNodeUpdate = serializedObject.FindProperty("FullNodeUpdate");
            _secToUpdate = serializedObject.FindProperty("SecToUpdate");
            _forceFlat = serializedObject.FindProperty("ForceFlat");
            _turnOnAutoLayout = serializedObject.FindProperty("TurnOnAutoLayout");
            _ignoreEffects = serializedObject.FindProperty("IgnoreEffects");
            figmaIndex = target as FigmaIndex;
            ReadFromEditorUI(_ignoreEffects.boolValue, _forceFlat.boolValue, _turnOnAutoLayout.boolValue, _textureScale.floatValue);
        }

        public async override void OnInspectorGUI()
        {
            base.OnInspectorGUI();

            if (FUBuildData == null)
            {
                FUBuildData = Resources.Load("FigmaOCUIBuildData") as FigmaOCUIBuildData;
            }
            if (FigmaOCUICore.Token == null && FUBuildData != null)
            {
                FigmaOCUICore.Token = FUBuildData.FigmaToken;
            }

            using (new GUILayout.HorizontalScope())
            {
                EditorGUILayout.PropertyField(_texture, new GUIContent("Texture"));
                if (GUILayout.Button("Update", GUILayout.Width(60)))
                {
                    Task<bool> result = UpdateTextureScale();
                }
            }

            //EditorGUILayout.PrefixLabel("Scale Texture");
            EditorGUILayout.Slider(_textureScale, 1f, 4f);

            EditorGUILayout.Separator();
            try
            {
                using (new GUILayout.HorizontalScope("Box"))
                {
                    using (new GUILayout.VerticalScope())
                    {
                        EditorGUI.BeginChangeCheck();

                        _stayUpdated.boolValue = EditorGUILayout.BeginToggleGroup("Auto-update", _stayUpdated.boolValue);

                        if (EditorGUI.EndChangeCheck())
                        {
                            _fullNodeUpdate.boolValue = false;
                            alwaysUpdateImage = _stayUpdated.boolValue ? true : false;
                        }
                        EditorGUILayout.PropertyField(_secToUpdate, new GUIContent("Update in seconds", "0 will only update the layer at the start of the prototype. For regular updates define interval in seconds"), GUILayout.ExpandWidth(false));

                        _fullNodeUpdate.boolValue = EditorGUILayout.Toggle("Update Transforms", _fullNodeUpdate.boolValue);
                        if (_fullNodeUpdate.boolValue)
                        {
                            alwaysUpdateImage = false;
                        }
                        EditorGUILayout.EndToggleGroup();
                    }
                    EditorGUILayout.Separator();

                    using (new GUILayout.VerticalScope())
                    {
                        if (GUILayout.Button("Sync Full node", GUILayout.MinWidth(100)))
                        {
                            trans = Selection.activeGameObject.transform;
                            if (canvasTrans == null)
                            {
                                canvasTrans = FigmaOCUICore.FindCanvasTransform(trans);
                            }

                            await FigmaOCUICore.UpdateNode(figmaIndex, trans, _updateBranch.boolValue, true, null, null, canvasTrans, FigmaOCUICore.CurrentFigmaSettings);
                        }
                        EditorGUILayout.PropertyField(_updateBranch, new GUIContent("Update Branch"), GUILayout.ExpandWidth(false));
                    }
                    //_updateBranch.boolValue = EditorGUILayout.Toggle("Update children", _updateBranch.boolValue);
                    //EditorGUILayout.PropertyField(_stayUpdated, new GUIContent("Always Update"), GUILayout.ExpandWidth(false));
                }
            }
            catch
            {

            }
            serializedObject.ApplyModifiedProperties();
            EditorUtility.SetDirty(this);
        }
    
        public async Task<bool> UpdateTextureScale()
        {
            bool success = true;
            trans = Selection.activeGameObject.transform;

            if (canvasTrans == null)
            {
                canvasTrans = FigmaOCUICore.FindCanvasTransform(trans);
            }
            // targets = Unity editor variable for selected gameobject
            if (targets?.Length > 0)
            {
                for (int i = 0, count = targets.Length; i < count; i++)
                {
                    //bool success = await figmaIndex.UpdateNodeImage(trans, figmaIndex, null, figmaIndex.UpdateBranch);
                    FigmaIndex currentFigmaIndex = targets[i] as FigmaIndex;
                    FigmaSettings nodeFigmaSetting = new FigmaSettings();
                    ReadFromEditorUI(currentFigmaIndex.IgnoreEffects, currentFigmaIndex.ForceFlat, currentFigmaIndex.TurnOnAutoLayout, currentFigmaIndex.TextureScale);

                    if (currentFigmaIndex != null)
                    {
                        (JSONNode currentNode, JSONNode parentNode) = await FigmaOCUICore.TraverseNodeTreeAndGetJSONNode(currentFigmaIndex.FileId, currentFigmaIndex.NodeIdTree, FigmaOCUICore.Token);
                        bool result = await FigmaOCUICore.UpdateNode(currentFigmaIndex, currentFigmaIndex.transform, currentFigmaIndex.UpdateBranch, false, currentNode, parentNode, canvasTrans, nodeFigmaSetting);
                        if (!result)
                        {
                            success = result;
                        }
                        Debug.Log("Updated: " + currentFigmaIndex.NodeId);
                    }
                }
            }
            return success;
        }

        private void ReadFromEditorUI( bool ignoreEffects, bool forceFlat, bool turnOnAutoLayout, float textureScale)
        {
            nodeFigmaSettings.ignoreEffects = ignoreEffects;
            nodeFigmaSettings.forceFlat = forceFlat;
            nodeFigmaSettings.textureScale = textureScale;
            nodeFigmaSettings.turnOnAutoLayout = turnOnAutoLayout;
        }
    }
#endif
}



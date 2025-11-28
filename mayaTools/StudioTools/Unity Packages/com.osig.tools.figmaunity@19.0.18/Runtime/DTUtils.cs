using System.Collections;
using System.Collections.Generic;
using System.IO;
using SimpleJSON;
using TMPro;
using UnityEditor;
using UnityEngine;
#if OCUI
using OSIG.Tools.Layout;
using OSIG.Tools.Units;
#endif

namespace FigmaUnity
{
    /// <summary>
    ///
    /// DTUtils = Design Tools Utility.
    ///
    /// These are common utility functions that can be shared between multiple design tools
    /// such as Sketch-Unity and Figma-Unity etc.
    ///
    /// </summary>

    public enum Pivot
    {
        TopLeft,
        Center
    }

    public static class DTUtils
    {

        private const float canvasScale = 1f;
        public const float DEFAULT_CANVAS_DIST = 0.4f;

        public static string FIGMAUNITY_TEXTURE_DIR = Path.Combine("FigmaUnity", "Textures", "Figma");
        public static string FIGMAUNITY_ASSETS_DIR = Path.Combine("FigmaUnity", "Assets");
        public const string DEFAULT_FONTNAME = "Roboto_Regular";

        public const float PIXEL_TO_METER = 1100.0f;
        public const int FIGMA_TO_TMP_FONTSIZE_FACTOR = 10;
        public const int FIGMA_TO_TMPUI_FONTSIZE_FACTOR = 1;
        public static Vector3 CANVAS_SCALE = new Vector3(canvasScale, canvasScale, canvasScale);

        public static string ITK_COMMON_SETUP_NAME = "ITKCommonSetup";
        public static readonly string ITK_COMMON_SETUP_PATH = "Packages/com.itk.full/Prefabs/" + ITK_COMMON_SETUP_NAME + ".prefab";
        public static readonly string PREFAB_FOL_PATH = "Packages/com.osig.ocui.components/Foundation/Components/Prefabs";

        public static readonly string OCF_PANEL_NAME = "OCFPanel";
        public static readonly string OC_SCROLLVIEW_NAME = "OCScrollView_variant";
        public static readonly string BUTTON_SM_DEF_NAME = "Button_SM_Def";
        public static readonly string TOGGLE_SM_DEF_NAME = "Toggle_SM_Def";
        public static readonly string ITK_BUTTON_COLLIDER_NAME = "itk_button_collider";
        public static readonly string ITK_TOGGLE_COLLIDER_NAME = "itk_toggle_collider";


        public static readonly string FigmaEditorCacheDirectory = Path.Combine("com.osig.tools.figmaunity", "Editor", "CacheData");

        public static Dictionary<string, TMP_FontAsset> TMPFontList;
        public static List<KeyValuePair<string, string>> FontList;

        public static string[] fontFolders = new string[] {
            // Path.Combine ("Packages", "com.thirdparty.fonts.roboto") - does not work AssetDatabase.FindAssets()
            "Packages/com.thirdparty.fonts.roboto",
            "Packages/com.thirdparty.fonts.segoeui",
            "Packages/com.thirdparty.fonts.lomino",
        };

        public static string COLLIDER_NAME = "_cldr";

        private static Vector3 newPos = new Vector3(0, 0, 0);

        public static GameObject InstantiateITKRig()
        {
            GameObject itkRig = null;
            itkRig = GameObject.Find(ITK_COMMON_SETUP_NAME);

            if (itkRig == null)
            {
                GameObject itkRigPrefab = (GameObject)Resources.Load("ITKCommonSetup", typeof(GameObject));// AssetDatabase.LoadAssetAtPath (ITK_COMMON_SETUP_PATH, typeof (GameObject));
                itkRig = (GameObject)GameObject.Instantiate(itkRigPrefab);
                itkRig.name = itkRigPrefab.name;
            }
            return itkRig;
        }


        public static List<string> FindFiles(string path, string fileExt, string fileNameEndsWith = null, bool returnSystemPath = true)
        {
            List<string> fileList = new List<string>();
            if (Directory.Exists(path))
            {
                string[] directories = System.IO.Directory.GetDirectories(path);
                for (int i = 0; i < directories.Length; i++)
                {
                    fileList.AddRange(FindFiles(Path.Combine(path, directories[i]), fileExt));
                }

                string[] files;
                if (fileNameEndsWith != null)
                {
                    files = System.IO.Directory.GetFiles(path, "*" + fileNameEndsWith + "." + fileExt);
                }
                else
                {
                    files = System.IO.Directory.GetFiles(path, "*." + fileExt);
                }

                if (returnSystemPath)
                {
                    for (int i = 0; i < files.Length; i++)
                    {
                        if (files[i].Contains("Assets/"))
                        {
                            fileList.Add(files[i].Replace(Application.dataPath, "Assets"));
                        }
                        else if (files[i].Contains("Packages/"))
                        {
                            fileList.Add(files[i].Replace(Application.dataPath, "Packages"));
                        }
                    }
                }
                else
                {
                    for (int i = 0; i < files.Length; i++)
                    {
                        fileList.Add(files[i]);
                    }
                }
            }
            return fileList;
        }

        public static TextAlignmentOptions FigmaTMPAlignment(JSONNode node)
        {
            string vertAlignment = node["style"]["textAlignVertical"].Value.ToLower();
            string horizAlignment = node["style"]["textAlignHorizontal"].Value.ToLower();

            TextAlignmentOptions alignment = new TextAlignmentOptions();

            if (horizAlignment == "left")
            {
                if (vertAlignment == "top")
                {
                    alignment = TextAlignmentOptions.TopLeft;
                }
                else if (vertAlignment == "center")
                {
                    alignment = TextAlignmentOptions.MidlineLeft;
                }
                else
                {
                    alignment = TextAlignmentOptions.BottomLeft;
                }
            }
            else if (horizAlignment == "right")
            {
                if (vertAlignment == "top")
                {
                    alignment = TextAlignmentOptions.TopRight;
                }
                else if (vertAlignment == "center")
                {
                    alignment = TextAlignmentOptions.MidlineRight;
                }
                else
                {
                    alignment = TextAlignmentOptions.BottomRight;
                }
            }

            else if (horizAlignment == "center")
            {
                if (vertAlignment == "top")
                {
                    alignment = TextAlignmentOptions.Top;
                }
                else if (vertAlignment == "center")
                {
                    alignment = TextAlignmentOptions.Midline;
                }
                else
                {
                    alignment = TextAlignmentOptions.Bottom;
                }
            }

            return alignment;
        }

        public static string FindFontName(JSONNode node)
        {
            string fontName = node["style"]["fontFamily"].Value;
            int fontWeight = node["style"]["fontWeight"].AsInt;
            //string fontStyle = node["style"]["fontPostScriptName"].Value;
            switch (fontWeight)
            {
                case 5:
                    fontName += "_Regular";
                    break;
                case 3:
                    fontName += "_Light";
                    break;
                case 6:
                    fontName += "_Medium";
                    break;
                case 9:
                    fontName += "_Bold";
                    break;
                case 11:
                    fontName += "_Black";
                    break;
                default:
                    fontName += "_Regular";
                    break;
            }

            //if (fontStyle == "italic") {
            //    fontName += "Italic";
            //}

            return fontName;
        }

        public static RectTransform SetRectTransformAnchor(RectTransform rect, Pivot? pivot = null)
        {
            // anchoring - top left
            rect.anchorMin = new Vector2(0.0f, 1.0f);
            rect.anchorMax = new Vector2(0.0f, 1.0f);

            if (pivot == Pivot.Center)
            {
                // pivoting - center
                rect.pivot = new Vector2(0.5f, 0.5f);
            }
            else
            {
                // pivoting - topleft
                rect.pivot = new Vector2(0.0f, 1.0f);
            }

            return rect;
        }
#if OCUI
        public static GameObject InstantiateImageCard(string prefabName, Transform parent, JSONNode node, float zDepth)
        {
            GameObject imageCard = null;
            RectTransform rect = null;
            GameObject imageCardPrefabFromLib = Resources.Load("OCFPanel") as GameObject;
            if (imageCardPrefabFromLib)
            {
                imageCard = GameObject.Instantiate(imageCardPrefabFromLib);
                //PrefabUtility.UnpackPrefabInstance (imageCard, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
                imageCard.name = prefabName;
                if (parent != null)
                {
                    imageCard.transform.SetParent(parent);
                }

                //Pivot selfPivot = Pivot.Center;
                rect = SetRectTransformAnchor(imageCard.GetComponent<RectTransform>());

                ProtokitUIPanel uiPanelScript = imageCard.GetComponent<ProtokitUIPanel>();
#if UNITY_EDITOR
                Undo.RecordObject(uiPanelScript, "ProtokitUIPanel Image");
#endif
                uiPanelScript.Radius = (2).AsPixels();
                uiPanelScript.ColorA = new Color(1, 1, 1, 1);
                uiPanelScript._imageMode = RoundedRect.ImageFitMode.Stretch;
            }
            return imageCard;
        }

#endif
        public static Vector3 GetPivotBasedPosition(RectTransform rect, Vector3 pos)
        {
            Vector3 newPos = Vector3.zero;
            Transform parentTrans = rect.parent;
            RectTransform parentRect = null;

            if (parentTrans != null)
            {
                parentRect = parentTrans.GetComponent<RectTransform>();
            }

            if (parentRect != null)
            {
                newPos.x += Mathf.Lerp(0, parentRect.sizeDelta[0], rect.anchorMin[0]);
                newPos.y += Mathf.Lerp(0, parentRect.sizeDelta[1], rect.anchorMin[1]);
            }

            newPos.x += Mathf.Lerp(0, rect.sizeDelta[0], rect.pivot.x);
            newPos.y += Mathf.Lerp(0, rect.sizeDelta[1], rect.pivot.y);

            newPos.x += pos.x;
            newPos.y += pos.y;

            newPos.y = -newPos.y;
            Debug.Log(rect.name + " : " + pos.x + " : " + newPos.x);

            return newPos;
        }

        public static void SetPivotBasedPosition(RectTransform rect, JSONNode node)
        {
            newPos.x = node["absoluteBoundingBox"]["x"].AsFloat;
            newPos.y = -(node["absoluteBoundingBox"]["y"].AsFloat);
            //rect.anchoredPosition3D = GetPivotBasedPosition(rect, newPos);
            rect.position = newPos;

        }

        public static RectTransform SetCanvasRectTrans(RectTransform rect)
        {
            // Bottom-Left anchor of Canvas
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.zero;
            rect.anchoredPosition3D = Vector3.zero;

            // Bottom-Left Pivot
            rect.pivot = Vector2.zero;
            return rect;
        }

        public static Transform SetCanvasNode(Transform child, Transform trans = null)
        {
            GameObject gameObj = trans.gameObject;
            if (trans == null)
            {
                gameObj = new GameObject("Canvas", typeof(Canvas));
                trans = gameObj.transform;
            }
#if OCUI
            OCUnitsSettings ocUnitSettings = trans.GetComponent<OCUnitsSettings>();
            if (ocUnitSettings == null)
            {
                ocUnitSettings = gameObj.AddComponent<OCUnitsSettings>();
            }
            ocUnitSettings.PixelConversion = OCPixelsToMetersConversion.PixelsToMeters;
            ocUnitSettings.PixelsPerMeter = PIXEL_TO_METER;
#endif
            RectTransform rectTrans = trans.GetComponent<RectTransform>();
            if (rectTrans == null)
            {
                rectTrans = gameObj.AddComponent<RectTransform>();
            }
            rectTrans.sizeDelta = Vector2.one;
            child.SetParent(trans);
            return trans;
        }

        public static void SetRectTransformAnchor(RectTransform rectTrans, RectTransform parent, JSONNode node, int level)
        {

            float w = node["absoluteBoundingBox"]["width"];
            float h = node["absoluteBoundingBox"]["height"];

            // relativeTransform //
            float x = node["relativeTransform"][0][2].AsFloat;
            float y = node["relativeTransform"][1][2].AsFloat;

            if (level == 0)
            {
                //offset = new Vector2(x, y);
                x = 0;
                y = 0;
            }

            float rx = x;
            float ry = -y;
            float minx = rx / parent.rect.width;
            float maxx = (rx + w) / parent.rect.width;
            float miny = (parent.rect.height + ry - h) / parent.rect.height;
            float maxy = (parent.rect.height + ry) / parent.rect.height;

            if (level == 0)
            {
                miny = 1;
                maxy = 0;
            }

            // Horizontal //
            string horz = node["constraints"]["horizontal"].Value;
            if (horz == "LEFT")
            {
                rectTrans.anchorMin = new Vector2(0, rectTrans.anchorMin.y);
                rectTrans.anchorMax = new Vector2(0, rectTrans.anchorMax.y);
                rectTrans.offsetMin = new Vector2(rx, rectTrans.offsetMin.y);
                rectTrans.offsetMax = new Vector2(rx + w, rectTrans.offsetMax.y);
            }
            else if (horz == "RIGHT")
            {
                rectTrans.anchorMin = new Vector2(1, rectTrans.anchorMin.y);
                rectTrans.anchorMax = new Vector2(1, rectTrans.anchorMax.y);
                rectTrans.offsetMin = new Vector2(-parent.rect.width + rx, rectTrans.offsetMin.y);
                rectTrans.offsetMax = new Vector2(-parent.rect.width + rx + w, rectTrans.offsetMax.y);
            }
            else if (horz == "LEFT_RIGHT")
            {
                rectTrans.anchorMin = new Vector2(0, rectTrans.anchorMin.y);
                rectTrans.anchorMax = new Vector2(1, rectTrans.anchorMax.y);
                rectTrans.offsetMin = new Vector2(rx, rectTrans.offsetMin.y);
                rectTrans.offsetMax = new Vector2(-parent.rect.width + rx + w, rectTrans.offsetMax.y);
            }
            else if (horz == "CENTER")
            {
                rectTrans.anchorMin = new Vector2(0.5f, rectTrans.anchorMin.y);
                rectTrans.anchorMax = new Vector2(0.5f, rectTrans.anchorMax.y);
                rectTrans.offsetMin = new Vector2(-parent.rect.width * 0.5f + rx, rectTrans.offsetMin.y);
                rectTrans.offsetMax = new Vector2(-parent.rect.width * 0.5f + rx + w, rectTrans.offsetMax.y);
            }
            else if (horz == "SCALE")
            {
                rectTrans.anchorMin = new Vector2(minx, rectTrans.anchorMin.y);
                rectTrans.anchorMax = new Vector2(maxx, rectTrans.anchorMax.y);
                rectTrans.offsetMin = new Vector2(0, rectTrans.offsetMin.y);
                rectTrans.offsetMax = new Vector2(0, rectTrans.offsetMax.y);
            }

            // Vertical //
            string vert = node["constraints"]["vertical"].Value;
            if (vert == "TOP")
            {
                rectTrans.anchorMin = new Vector2(rectTrans.anchorMin.x, 1);
                rectTrans.anchorMax = new Vector2(rectTrans.anchorMax.x, 1);
                rectTrans.offsetMin = new Vector2(rectTrans.offsetMin.x, ry - h);
                rectTrans.offsetMax = new Vector2(rectTrans.offsetMax.x, ry);
            }
            else if (vert == "BOTTOM")
            {
                rectTrans.anchorMin = new Vector2(rectTrans.anchorMin.x, 0);
                rectTrans.anchorMax = new Vector2(rectTrans.anchorMax.x, 0);
                rectTrans.offsetMin = new Vector2(rectTrans.offsetMin.x, parent.rect.height + ry - h);
                rectTrans.offsetMax = new Vector2(rectTrans.offsetMax.x, parent.rect.height + ry);
            }
            else if (vert == "TOP_BOTTOM")
            {
                rectTrans.anchorMin = new Vector2(rectTrans.anchorMin.x, 0);
                rectTrans.anchorMax = new Vector2(rectTrans.anchorMax.x, 1);
                rectTrans.offsetMin = new Vector2(rectTrans.offsetMin.x, parent.rect.height + ry - h);
                rectTrans.offsetMax = new Vector2(rectTrans.offsetMax.x, ry);
            }
            else if (vert == "CENTER")
            {
                rectTrans.anchorMin = new Vector2(rectTrans.anchorMin.x, 0.5f);
                rectTrans.anchorMax = new Vector2(rectTrans.anchorMax.x, 0.5f);
                rectTrans.offsetMin = new Vector2(rectTrans.offsetMin.x, parent.rect.height * 0.5f + ry - h);
                rectTrans.offsetMax = new Vector2(rectTrans.offsetMax.x, parent.rect.height * 0.5f + ry);
            }
            else if (vert == "SCALE")
            {
                rectTrans.anchorMin = new Vector2(rectTrans.anchorMin.x, miny);
                rectTrans.anchorMax = new Vector2(rectTrans.anchorMax.x, maxy);
                rectTrans.offsetMin = new Vector2(rectTrans.offsetMin.x, 0);
                rectTrans.offsetMax = new Vector2(rectTrans.offsetMax.x, 0);
            }
        }

        public static void RotateNode(GameObject obj, Vector3 rotation)
        {
            RectTransform rectTrans;

            Transform[] childTransforms = obj.GetComponentsInChildren<Transform>();
            Vector3 pos = new Vector3();
            float width = 0.0f;
            float height = 0.0f;

            int numberOfChildren = 0;

            if (obj.transform.childCount >= 1)
            {
                numberOfChildren = childTransforms.Length;

                for (int i = 1; i < numberOfChildren; i++)
                {
                    RectTransform trans = childTransforms[i].GetComponent<RectTransform>();
                    Bounds bounds = new Bounds(trans.anchoredPosition3D, new Vector3(trans.rect.width, trans.rect.height, 0.0f));
                    pos += trans.rotation * bounds.center;
                    width += trans.rect.width;
                    height += trans.rect.height;
                }

                pos /= numberOfChildren - 1;
                width /= numberOfChildren - 1;
                height /= numberOfChildren - 1;
            }
            else
            {
                RectTransform trans = obj.GetComponent<RectTransform>();
                Bounds bounds = new Bounds(trans.anchoredPosition3D, new Vector3(trans.rect.width, trans.rect.height, 0.0f));
                pos = trans.rotation * bounds.center;
                width = trans.rect.width;
                height = trans.rect.height;
            }

            GameObject centerObj = new GameObject("rotation");
            rectTrans = centerObj.AddComponent<RectTransform>();
            rectTrans = SetRectTransformAnchor(rectTrans);
            centerObj.transform.SetParent(obj.transform);
            rectTrans.anchoredPosition3D = pos;
            rectTrans.localScale = Vector3.one;
            rectTrans.sizeDelta = new Vector2(width, height);
            rectTrans = UpdatePivot(rectTrans, new Vector2(0.5f, 0.5f));

            for (int i = 1; i < numberOfChildren; i++)
            {
                childTransforms[i].SetParent(centerObj.transform);
            }

            rectTrans.Rotate(rotation);
        }

        public static RectTransform UpdatePivot(RectTransform rectTransform, Vector2 pivot)
        {
            // This function updates the pivot point keeping position the same
            Vector3 deltaPosition = rectTransform.pivot - pivot; // get change in pivot

            deltaPosition.Scale(rectTransform.rect.size); // apply sizing
            deltaPosition.Scale(rectTransform.localScale); // apply scaling
            deltaPosition = rectTransform.rotation * deltaPosition; // apply rotation

            rectTransform.pivot = pivot; // change the pivot
            rectTransform.localPosition -= deltaPosition; // reverse the position change
            return rectTransform;
        }

#if UNITY_EDITOR

        public static GameObject LoadCachePrefab(string prefabName)
        {
            string absolutePath = Path.Combine(Application.dataPath, DTUtils.FigmaEditorCacheDirectory, prefabName + ".prefab");
            string relativePath = Path.Combine("Assets", DTUtils.FigmaEditorCacheDirectory, prefabName + ".prefab");
            if (File.Exists(absolutePath))
            {
                return PrefabUtility.LoadPrefabContents(relativePath);
            }
            return null;
        }

        public static bool StoreTreeAsPrefabs(Transform node, bool destruct, int level)
        {
            while (node.transform.childCount > 0)
            {
                // Without this while loop some children stay attached.
                for (int i = 0; i < node.childCount; i++)
                {
                    Transform child = node.GetChild(i);
                    child.parent = null;
                    StoreTreeAsPrefabs(child, destruct, level + 1);
                }
            }

            FigmaIndex ind = node.GetComponent<FigmaIndex>();

            if (ind != null)
            {
                node.name = node.GetComponent<FigmaIndex>().NodeId;
                if (node.name.Contains("/"))
                {
                    node.name = node.name.Replace("/", "-");
                }
                if (node.name.Contains("\\"))
                {
                    node.name = node.name.Replace("\\", "-");
                }

                PrefabUtility.SaveAsPrefabAsset(node.gameObject, System.IO.Path.Combine("Assets", DTUtils.FigmaEditorCacheDirectory, node.name + ".prefab"));
            }

            if (destruct && level > 0)
            {
                try
                {
                    UnityEngine.Object.DestroyImmediate(node.gameObject, true);
                    return true;
                }
                catch
                {
                    Debug.Log("Could not destroy : " + node.gameObject.name);
                }
            }
            return false;
        }

        public static Object SaveAssetAtPath(string dirPath, string fileName, Object asset)
        {
            if (!dirPath.StartsWith("Assets"))
            {
                dirPath = Path.Combine("Assets", dirPath);
            }

            if (!Directory.Exists(dirPath))
            {
                Directory.CreateDirectory(dirPath);
            }
            string filePath = Path.Combine(dirPath, fileName + ".asset");
            string absoluteFilePath = filePath.StartsWith("Assets") ? Path.Combine(Application.dataPath, filePath.Substring(7)) : Path.Combine(Application.dataPath, filePath);
            absoluteFilePath = absoluteFilePath.Replace(":", "_");
            filePath = filePath.Replace(":", "_");
            if (File.Exists(absoluteFilePath))
            {
                AssetDatabase.DeleteAsset(filePath);
            }

            AssetDatabase.CreateAsset(asset, filePath);
            AssetDatabase.SaveAssets();
            return asset;
        }
#endif
    }
}
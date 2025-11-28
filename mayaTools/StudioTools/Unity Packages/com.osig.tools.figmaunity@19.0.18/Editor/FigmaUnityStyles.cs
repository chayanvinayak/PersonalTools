using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
public class FigmaUnityStyles
{ 
    private const string SKIN_PATH = "Packages/com.osig.tools.figmaunity/Editor/FigmaUnitySkin.guiskin";

    private static GUISkin _cachedSkin;
    public static GUISkin Skin
    {
        get
        {
            if (_cachedSkin == null)
            {
                //TODO: what is the best way to load a specific asset at edit time?  Don't want to use Resources folder
                //      because then browser assets get auto-bundled into every build
                _cachedSkin = AssetDatabase.LoadAssetAtPath<GUISkin>(SKIN_PATH);
            }
            return _cachedSkin;
        }
    }

    public static readonly GUIStyle Refresh = Skin.FindStyle("Refresh");
   
}

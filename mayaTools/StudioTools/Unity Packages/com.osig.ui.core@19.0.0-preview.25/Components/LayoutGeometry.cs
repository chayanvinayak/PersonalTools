#if UNITY_EDITOR
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

internal static class LayoutGeometry {
    private static string cachedUICorePath;
    public static string UICorePath {
        get {
            if (cachedUICorePath == null) {
                var ms = ScriptableObject.CreateInstance(typeof(UICoreRoot));
                cachedUICorePath = (ms as UICoreRoot).RootPath();
                ScriptableObject.DestroyImmediate(ms);
            }
            return cachedUICorePath;
        }
    }

    [MenuItem("GameObject/3D Object/Protokit/Layout Cube", priority = 100)]
    private static void LayoutGeometry_Cube(MenuCommand menuCommand) {

        var prefabPath = Path.Combine(UICorePath, "Components/Prefabs/LayoutCube.prefab");
        var o = AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);

        GameObject instance = GameObject.Instantiate(o);

        if (instance == null) {
            return;
        }

        instance.name = "Cube";
        Selection.activeGameObject = instance;
    }
}
#endif

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools {

  [CreateAssetMenu(menuName = "ProtoKit/Mipped Thumbnail Generator")]
  public class MippedThumbnailGenerator : ScriptableObject {

    public Texture2D SourceImage;

    [ContextMenu("Generate Thumbnail")]
    public void Generate() {
      if (SourceImage == null) {
        return;
      }

      var myPath = AssetDatabase.GetAssetPath(this);
      if (string.IsNullOrEmpty(myPath)) {
        return;
      }

      if (SourceImage.width != SourceImage.height) {
        return;
      }

      var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(myPath);

      if (tex != null && (tex.width != SourceImage.width * 2 || tex.height != SourceImage.height * 2)) {
        GameObject.DestroyImmediate(tex, allowDestroyingAssets: true);
        tex = null;
      }

      if (tex == null) {
        tex = new Texture2D(SourceImage.width * 2, SourceImage.height * 2, TextureFormat.ARGB32, mipChain: true);
        tex.filterMode = FilterMode.Trilinear;
        tex.wrapMode = TextureWrapMode.Clamp;

        AssetDatabase.AddObjectToAsset(tex, this);
        AssetDatabase.SaveAssets();
      }

      tex.name = SourceImage.name + " (Mipped)";

      for (int i = 0; i < tex.mipmapCount; i++) {
        if (i == 1) {
          tex.SetPixels(SourceImage.GetPixels(), i);
        } else {
          int width = tex.width / (1 << i);
          int height = tex.height / (1 << i);

          Color[] colors = new Color[width * height];
          for (int j = 0; j < colors.Length; j++) {
            colors[j] = new Color(0, 0, 0, 0);
          }

          tex.SetPixels(colors, i);
        }
      }

      tex.Apply(updateMipmaps: false);
      AssetDatabase.SaveAssets();
      AssetDatabase.Refresh();
    }
  }
}
#endif

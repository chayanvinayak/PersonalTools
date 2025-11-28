using System.Collections.Generic;
using System.Linq;
using ITK;
using JetBrains.Annotations;
using UnityEngine;

public static class CachedClipMaterialProvider {
    public static Dictionary<(ITK.ClipModel clipModel, Material uiMaterial), Material> Cache = new Dictionary<(ClipModel clipModel, Material uiMaterial), Material>();


    [CanBeNull]
    public static Material RequestClipMaterialFromCache(ref ITK.ClipModel clipModel, ref Material uiMaterial) {
        if (clipModel == null || uiMaterial == null) {
            return null;
        }

        if (uiMaterial.IsKeywordEnabled("ITK_CLIPPING_ON")) {
            return uiMaterial;
        }
        PruneNullRefs(); // memory safeguard
        if(Cache.TryGetValue((clipModel, uiMaterial), out Material clipMaterial))
        {
            return clipMaterial;
        }
        var cachedClippedMaterial = Object.Instantiate(uiMaterial);
        cachedClippedMaterial.EnableKeyword("ITK_CLIPPING_ON");
        Cache.Add((clipModel,uiMaterial),cachedClippedMaterial);
        return cachedClippedMaterial;
    }


    private static void PruneNullRefs() {
        for (int i = 0; i < Cache.Count; i++) {
            var entry = Cache.ElementAt(i);
            if (entry.Key.clipModel == null || entry.Key.uiMaterial == null || entry.Value == null) {
                Cache.Remove(entry.Key);
            }
        }
    }



}

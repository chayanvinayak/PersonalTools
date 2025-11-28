using System;
using System.Collections;
using System.Collections.Generic;
using SimpleJSON;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.UI;

namespace FigmaUnity
{
    [Serializable]
    public class FigmaOverride
    {
        public string Text;
        public RectTransform ReplacementPrefab;
    }

    public class FigmaOCUILayout : MonoBehaviour
    {
        public string FileId;
        public string NodeId;
        public string NodeURL;
        public string Name;
        public bool NonDestructive = false;
        public bool UseDownloadedTexture = false;
        public bool TurnOnAutoLayout = false;
        public bool IgnoreEffects = true;
        public bool ForceFlat = false;
        public float TextureScale = 4f;
        public string Version;
        public string LatestVersion;
        public RectTransform FigmaPrefab;
        public List<FigmaOverride> Replacements = new List<FigmaOverride>();
    }
}
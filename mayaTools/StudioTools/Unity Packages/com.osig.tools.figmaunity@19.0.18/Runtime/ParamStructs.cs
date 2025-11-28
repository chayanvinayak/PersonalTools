using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using SimpleJSON;

namespace FigmaUnity
{
    // These are the collection of struct that will be used as large parameters/arguments of the function
    // using these struct we dont have to pass long list of parameters to a function.
    public struct ParamGenerateHierarchy
    {
        // These are all the variables that are needed inside GenerateHierarchyAndImageMapping()
        public string fileId;
        public RectTransform parentRectTrans;
        public JSONNode node;
        public JSONNode parentNode;
        public Transform canvasTrans;
        public int level;
        public int childIndex;
        public List<JSONNode> sibblingNodes;
        public string nodeIdTree;
        public FigmaSettings figmaSettings;

        public ParamGenerateHierarchy(string fileId, RectTransform parentRectTrans,JSONNode node, JSONNode parentNode, Transform canvasTrans, int level, int childIndex, List<JSONNode> sibblingNodes, string nodeIdTree, FigmaSettings figmaSettings)
        {
            this.fileId = fileId;
            this.parentRectTrans = parentRectTrans;
            this.node = node;
            this.parentNode = parentNode;
            this.canvasTrans = canvasTrans;
            this.level = level;
            this.childIndex = childIndex;
            this.sibblingNodes = sibblingNodes;
            this.nodeIdTree = nodeIdTree;
            this.figmaSettings = figmaSettings;
        }
        public ParamGenerateHierarchy(ParamGenerateHierarchy param)
        {
            this = param;
        }

    };

    
}

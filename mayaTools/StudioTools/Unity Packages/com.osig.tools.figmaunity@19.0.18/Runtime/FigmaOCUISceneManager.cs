using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;



namespace FigmaUnity
{
    public class FigmaOCUISceneManager : MonoBehaviour
    {
        public FigmaOCUIBuildData FUBuildData = null;
        

        public class ButtonActiveManager : UnityEvent<GameObject, string>
        {

        }

        public ButtonActiveManager BtnActiveManager;
        void Start()
        {
            if (FUBuildData == null)
            {
                FUBuildData = Resources.Load("FigmaOCUIBuildData") as FigmaOCUIBuildData;
            }
            if (FigmaOCUICore.Token == null && FUBuildData != null)
            {
                FigmaOCUICore.Token = FUBuildData.FigmaToken;
            }
            if (DTUtils.TMPFontList == null)
            {
                DTUtils.TMPFontList = FigmaOCUICore.FindTMProFontsInProject();
            }
        }
        
        public void ManageActiveSet(GameObject activeButtonGameObj, string ButtonSetName)
        {

        }
    }

}
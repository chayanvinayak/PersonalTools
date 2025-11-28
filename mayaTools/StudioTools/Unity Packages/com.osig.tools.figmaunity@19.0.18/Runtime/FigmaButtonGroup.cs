using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace FigmaUnity
{
    [System.Serializable]

    public class FigmaButtonGroup : FigmaInteractiveElementGroup
    {
        public string GroupName = string.Empty;
        
        [SerializeField]
        public List<FigmaButton> FigmaButtons = new List<FigmaButton>();

        public void SwitchOtherButtonsToNormalState(FigmaButton activeButton)
        {
            for(int i =0, count = FigmaButtons.Count; i< count; i++)
            {
                if (FigmaButtons[i].IsActive && FigmaButtons[i] != activeButton)
                {
                    FigmaButtons[i].SetActive(false);
                    FigmaButtons[i].TransitionToState(FigmaOCUICore.NORMAL_STATE_NAME);
                }
            }
        }
    }
}

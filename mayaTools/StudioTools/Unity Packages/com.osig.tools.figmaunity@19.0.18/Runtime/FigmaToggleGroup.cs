using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace FigmaUnity
{

    public class FigmaToggleGroup : FigmaInteractiveElementGroup
    {
        public string GroupName = string.Empty;
        
        [SerializeField]
        public List<FigmaToggle> FigmaToggles = new List<FigmaToggle>();

        public void SwitchOtherTogglesToOffState(FigmaToggle activeToggle)
        {
            for(int i =0, count = FigmaToggles.Count; i< count; i++)
            {
                if (FigmaToggles[i].IsActive && FigmaToggles[i] != activeToggle)
                {
                    FigmaToggles[i].SetActive(false);
                    FigmaToggles[i].TransitionToState(FigmaOCUICore.OFF_STATE_NAME);
                }
            }
        }
    }
}

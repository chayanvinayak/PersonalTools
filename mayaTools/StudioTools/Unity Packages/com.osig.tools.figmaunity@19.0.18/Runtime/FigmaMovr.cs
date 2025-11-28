using System.Collections;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;


namespace FigmaUnity
{
    public class FigmaMovr : MonoBehaviour
    {
        private FigmaButton button;
        private void Start()
        {
/*            button = GetComponentInChildren<FigmaButton>();
            var boxElement = GetComponent<BoxElement>();
            if (boxElement != null)
            {
                boxElement.ManipulatorDown.AddListener(OnClick);
                //boxElement.HoverEnter.AddListener(OnHoverEnter);
                //boxElement.HoverExit.AddListener(OnHoverExit);
            }*/
        }

/*        public async void OnClick(ITKEventArgs eventArgs) {
            await SyncFigmaFile();
        }*/

        public async Task<string> SyncFigmaFile(){
            string token = "158336-9c3e435e-d34c-4604-bf64-82f228e50d12";
            string fileId = "m4glYPDsJ4vG4GnAYfK6VJ";
            string nodeId = "2:0";
            bool nonDestructive = false;
            bool useDownloadedTex = false;
            bool ignoreEffects = true;
            bool forceFlat = false;
            bool turnOnAutoLayout = false;
            GameObject newGameObj = new GameObject();
            Debug.Log("Calling");
            return await FigmaOCUICore.SyncNode(token, 
                                                fileId, nodeId, 
                                                newGameObj.transform, FigmaOCUICore.CurrentFigmaSettings);
        }
    }
}
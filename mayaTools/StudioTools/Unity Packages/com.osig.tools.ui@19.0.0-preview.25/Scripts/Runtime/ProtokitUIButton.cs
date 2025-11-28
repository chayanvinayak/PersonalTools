using ITK;
using OSIG.Tools.Layout;
using OSIG.Tools.Units;
using UnityEngine;

namespace ProtoKitUI {

    public enum ProtokitUIButtonState {
        Default, Pressed, Hovered, Disabled
    }


    public class ProtokitUIButton : ProtokitUIBehaviour, IProvideUIElementSize {
        #region PUBLIC

        public ProtokitUIButtonState StartState;





        #endregion

        #region PROPERTIES

        #endregion




        #region IMPLEMENTATION

        public override void OnPressStrengthChanged(ManipulationChangedEventArgs<float> eventArgs) {

            base.OnPressStrengthChanged(eventArgs);
            PressNormalizedAmount = eventArgs.NewValue;
            //Implement poke
        }

        private void UpdateElevation() {
            if(LayoutComponentBase == null){
                return;
            }
            var data = LayoutComponentBase.GetAttachData() as OCInsetAttachData;
            data.SetZAlignment(OCLayoutPadding.Alignment.NegOut);
        }

        private void UpdateText() {
            //TODO
        }

        protected override void ForceUpdateProperties() {
            base.ForceUpdateProperties();
            
        }

        protected override void EnsureValidReferences() {
            base.EnsureValidReferences();
        }

        // IProvideUIElementSize



        #endregion
    }
}

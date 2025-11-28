using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.StateMachines;
using ITK;

public class OCButtonMachine : MonoBehaviour {

    public const string NORMAL = "Normal";
    public const string HOVER = "Hover";
    public const string PRESS = "Press";

    [SerializeField]
    [RequireStates(NORMAL, HOVER, PRESS)]
    private StateMachine _machine = default;

    private Element _element;
    private ButtonModel _buttonModel;

    void OnEnable() {
        _machine.Create(this, NORMAL);

        _element = GetComponent<BoxElement>();
        _buttonModel = GetComponent<ButtonModel>();

        _element.HoverEnter.AddListener(OnHoverEnter);
        _element.HoverExit.AddListener(OnHoverExit);
        _buttonModel.PressedChanged.AddListener(OnPressedChanged);
    }

    void OnDisable() {
        _machine.Destroy();

        _element.HoverEnter.RemoveListener(OnHoverEnter);
        _element.HoverExit.RemoveListener(OnHoverExit);
        _buttonModel.PressedChanged.RemoveListener(OnPressedChanged);
    }

    private void OnHoverEnter(ManipulationEventArgs args) {
        if (args.Target == _element) {
            _machine.TransitionToState(HOVER);
        }
    }

    private void OnHoverExit(ManipulationEventArgs args) {
        _machine.TransitionToState(NORMAL);
    }

    private void OnPressedChanged(ITKEventArgs args) {
        if (_buttonModel.IsPressed) {
            _machine.TransitionToState(PRESS);
        } else {
            _machine.TransitionToState(HOVER);
        }
    }
}

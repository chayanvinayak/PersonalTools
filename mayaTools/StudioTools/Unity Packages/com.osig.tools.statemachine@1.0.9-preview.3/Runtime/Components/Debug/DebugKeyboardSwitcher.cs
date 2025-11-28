// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [AddComponentMenu("Debug/Keyboard Switcher", order: 1000)]
  public class DebugKeyboardSwitcher : StateMachineDefinitionComponent<KeyCode> {

    public bool Enabled = true;
    public bool UseArrowKeys = true;
    public bool ForceInstantTransition = false;

    public override GUIContent PerComponentTitle => new GUIContent("Debug Key");

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      Dictionary<KeyCode, string> keyData = new Dictionary<KeyCode, string>();
      for (int i = 0; i < def.States.Count; i++) {
        keyData[PerStateData[i]] = def.States[i].Name;
      }

      machine.AddComponent(new KeyboardSwitcherComponent(keyData, this));
    }

    private class KeyboardSwitcherComponent : IStateMachineComponent {

      private DebugKeyboardSwitcher _def;
      private StateMachine _machine;

      private Dictionary<KeyCode, string> _keyData;

      public KeyboardSwitcherComponent(Dictionary<KeyCode, string> keyData, DebugKeyboardSwitcher def) {
        _keyData = keyData;
        _def = def;
      }

      public void OnAttachedToMachine(StateMachine machine) {
        _machine = machine;
        StateMachineDriverSingleton.OnLateUpdate += Tick;
      }

      public void OnRemovedFromMachine(StateMachine machine) {
        StateMachineDriverSingleton.OnLateUpdate -= Tick;
      }

      public void OnMachineUpdated(StateMachine machine) { }

      private void Tick() {
        if (_def.Enabled) {
          if (_def.UseArrowKeys) {
            if (Input.GetKeyDown(KeyCode.RightArrow)) {
              if (_def.ForceInstantTransition) {
                _machine.TransitionToNextSiblingInstantly();
              } else {
                _machine.TransitionToNextSibling();
              }
            }

            if (Input.GetKeyDown(KeyCode.LeftArrow)) {
              if (_def.ForceInstantTransition) {
                _machine.TransitionToPreviousSiblingInstantly();
              } else {
                _machine.TransitionToPreviousSibling();
              }
            }
          }

          foreach (var pair in _keyData) {
            if (Input.GetKeyDown(pair.Key)) {
              if (_def.ForceInstantTransition) {
                _machine.TransitionToStateInstantly(pair.Value);
              } else {
                _machine.TransitionToState(pair.Value);
              }
            }
          }
        }
      }
    }
  }
}

// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Serialization;

namespace OSIG.Tools.StateMachines {

  public class StateMachineDebug : MonoBehaviour {

    [Tooltip("When checked, pressing the left and right arrow keys will cycle through sibling states in the debuged state machine.")]
    [FormerlySerializedAs("AllowArrowKeyTransitions")]
    [SerializeField]
    private bool _allowArrowKeyTransitions = false;

    [Tooltip("When checked, this debug behaviour will also function in builds.  By default functionality is disabled in builds.")]
    [FormerlySerializedAs("EnabledInBuild")]
    [SerializeField]
    private bool _enabledInBuild = false;

    private IEnumerable<StateMachine> machines => GetComponents<IStateMachineContainer>().
                                                  Select(c => c.Machine).
                                                  Where(m => m != null && m.IsCreated);

    private void OnEnable() {
      if (!Application.isEditor && !_enabledInBuild) {
        enabled = false;
      }
    }

    private void Update() {
      if (_allowArrowKeyTransitions) {
        if (Input.GetKeyDown(KeyCode.LeftArrow)) {
          foreach (var machine in machines) {
            machine.TransitionToPreviousSibling();
          }
        }

        if (Input.GetKeyDown(KeyCode.RightArrow)) {
          foreach (var machine in machines) {
            machine.TransitionToNextSibling();
          }
        }
      }
    }

    private void OnGUI() {
      foreach (var machine in machines) {
        if (!machine.IsCreated) {
          GUILayout.Label($"{machine.Target.GetType().Name}: Not Created");
          continue;
        } else {
          GUILayout.Label($"{machine.Target.GetType().Name}: {string.Join(" to ", machine.StatePath.Select(s => s.Name))}", GUILayout.Height(20));
        }

        using (new GUILayout.HorizontalScope()) {
          foreach (var state in machine.States) {
            if (machine.IsTransitioningIntoState(state.Name)) {
              GUI.color = Color.yellow;
            }
            if (machine.IsTransitioningOutOfState(state.Name)) {
              GUI.color = new Color(1, 0.5f, 0.0f);
            }
            if (machine.IsInState(state.Name, includeDescendants: true)) {
              GUI.color = new Color(0.5f, 0.5f, 1.0f);
            }
            if (machine.IsInState(state.Name)) {
              GUI.color = Color.green;
            }

            if (GUILayout.Button(state.Name, GUILayout.ExpandWidth(false))) {
              machine.TransitionToState(state.Name);
            }

            GUI.color = Color.white;
          }
        }
      }
    }
  }
}

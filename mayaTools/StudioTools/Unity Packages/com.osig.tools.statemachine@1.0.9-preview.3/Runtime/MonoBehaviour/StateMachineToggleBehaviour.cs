// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace OSIG.Tools.StateMachines {

  public class StateMachineToggleBehaviour : StateMachineReferenceBehaviourBase {

    [SerializeField]
    private StatesRef _referenceState = default;

    [SerializeField]
    private bool _includeChildrenStates = false;

    [SerializeField]
    private UnityEvent _whenInReferenceState = default;

    [SerializeField]
    private UnityEvent _whenOutOfReferenceState = default;

    private List<string> _stateSet = new List<string>();

    public bool IsInReferenceState() {
      return Machine.IsInStateSet(_stateSet, _includeChildrenStates) ||
             Machine.IsTransitioningIntoStateSet(_stateSet, _includeChildrenStates);
    }

    public void Toggle() {
      if (IsInReferenceState()) {
        _whenInReferenceState.Invoke();
      } else {
        _whenOutOfReferenceState.Invoke();
      }
    }

    public void EnterReference() {
      if (!IsInReferenceState()) {
        _whenOutOfReferenceState.Invoke();
      }
    }

    public void ExitReference() {
      if (IsInReferenceState()) {
        _whenInReferenceState.Invoke();
      }
    }

    private void Awake() {
      if (Machine != null) {
        Machine.OnCreated += OnMachineCreated;

        if (Machine.IsCreated) {
          OnMachineCreated();
        }
      }
    }

    private void OnDestroy() {
      if (Machine != null) {
        Machine.OnCreated -= OnMachineCreated;
      }
    }

    private void OnMachineCreated() {
      _stateSet.Clear();
      foreach (var stateRef in _referenceState) {
        _stateSet.Add(Machine.FindStateName(stateRef));
      }
    }
  }
}

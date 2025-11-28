// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace OSIG.Tools.StateMachines {

  public sealed class StateEventBehaviour : StateMachineReferenceBehaviourBase {

    public const string INCLUDE_CHILDREN_STATES_PROPERTY_NAME = nameof(_includeChildrenStates);

    [SerializeField]
    private StatesRef _referenceState = default;

    [SerializeField]
    private bool _includeChildrenStates = false;

    [SerializeField]
    private UnityEvent OnBeginTransitioningIn = null;

    [SerializeField]
    private UnityEvent OnFinishTransitioningIn = null;

    [SerializeField]
    private UnityEvent OnBeginTransitioningOut = null;

    [SerializeField]
    private UnityEvent OnFinishTransitioningOut = null;

    private List<string> _stateSet = new List<string>();
    private State _state;

    private void Awake() {
      if (Machine != null) {
        Machine.OnCreated += OnMachineCreated;
        Machine.OnMachineUpdated += OnMachineUpdated;

        if (Machine.IsCreated) {
          OnMachineCreated();
          OnMachineUpdated();
        }
      }
    }

    private void OnDestroy() {
      if (Machine != null) {
        Machine.OnCreated -= OnMachineCreated;
        Machine.OnMachineUpdated -= OnMachineUpdated;
      }
    }

    private void OnMachineCreated() {
      _stateSet.Clear();
      foreach (var stateRef in _referenceState) {
        _stateSet.Add(Machine.FindStateName(stateRef));
      }

      _state = State.Out;

    }

    private void OnMachineUpdated() {
      State actualState = State.Out;
      if (Machine.IsInStateSet(_stateSet, _includeChildrenStates)) {
        actualState = State.In;
      } else if (Machine.IsTransitioningIntoStateSet(_stateSet, _includeChildrenStates)) {
        actualState = State.TransitioningIn;
      } else if (Machine.IsTransitioningOutOfStateSet(_stateSet, _includeChildrenStates)) {
        actualState = State.TransitioningOut;
      }

      int cyclesLeft = 10; //Sanity check to prevent editor lock

      while (_state != actualState) {
        switch (_state) {
          case State.Out:
            _state = State.TransitioningIn;
            OnBeginTransitioningIn?.Invoke();
            break;
          case State.TransitioningIn:
            _state = State.In;
            OnFinishTransitioningIn?.Invoke();
            break;
          case State.In:
            _state = State.TransitioningOut;
            OnBeginTransitioningOut?.Invoke();
            break;
          case State.TransitioningOut:
            _state = State.Out;
            OnFinishTransitioningOut?.Invoke();
            break;
        }

        if (cyclesLeft-- < 0) {
          break;
        }
      }
    }

    private enum State {
      Out,
      TransitioningIn,
      In,
      TransitioningOut
    }
  }
}

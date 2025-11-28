// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {

  /// <summary>
  /// If you want to use a StateMachine without writing your own component, you can use this
  /// MonoBehaviour to host any state machine.  It allows you to easily call methods like
  /// TransitionToState via UnityEvent, and provides a simple inspector interface for specifying
  /// the starting state.
  /// </summary>
  public sealed class StateMachineBehaviour : MonoBehaviour, IStateMachineContainer {

    [SerializeField]
    private StateMachine _machine = null;
    public StateMachine Machine {
      get => _machine;
      set {
        if (_machine == value) {
          return;
        }

        if (_machine != null && _machine.IsCreated) {
          _machine.Destroy();
        }

        if (value != null) {
          if (value.IsCreated) {
            value.Destroy();
          }
          if (Application.isPlaying && isActiveAndEnabled) {
            value.Create(this, _startingState);
          }
        }

        _machine = value;
      }
    }

    [SerializeField]
    private StateRef _startingState = default;
    public StateRef StartingState {
      get => _startingState;
      set => _startingState = value;
    }

    public void TransitionToState(string state) {
      CreateIfNotCreated();
      _machine.TransitionToState(state);
    }

    public void TransitionToStateInstantly(string state) {
      CreateIfNotCreated();
      _machine.TransitionToStateInstantly(state);
    }

    public void TransitionToNextSibling(bool cycleAtLastSibling = false) {
      CreateIfNotCreated();
      _machine.TransitionToNextSibling(cycleAtLastSibling);
    }

    public void TransitionToNextSiblingInstantly(bool cycleAtLastSibling = false) {
      CreateIfNotCreated();
      _machine.TransitionToNextSiblingInstantly(cycleAtLastSibling);
    }

    public void TransitionToPreviousSibling(bool cycleAtLastSibling = false) {
      CreateIfNotCreated();
      _machine.TransitionToPreviousSibling(cycleAtLastSibling);
    }

    public void TransitionToPreviousSiblingInstantly(bool cycleAtLastSibling = false) {
      CreateIfNotCreated();
      _machine.TransitionToPreviousSiblingInstantly(cycleAtLastSibling);
    }

    public void QueueTransitionToState(string destinationState) {
      CreateIfNotCreated();
      _machine.QueueTransitionToState(destinationState);
    }

    private void OnValidate() {
      if (_machine != null && _machine.FindStateName(_startingState) == null) {
        var ctx = _machine.StateRefContext;
        if (ctx != null && ctx.StateCount != 0) {
          _startingState = new StateRef(_machine.StateRefContext.GetStateId(0));
        }
      }
    }

    private void Awake() {
      CreateIfNotCreated();
    }

    private void OnDestroy() {
      if (_machine.IsCreated) {
        _machine.Destroy();
      }
    }

    private void CreateIfNotCreated() {
      if (!_machine.IsCreated) {
        OnValidate();

        _machine.Create(this, _startingState);
      }
    }
  }
}

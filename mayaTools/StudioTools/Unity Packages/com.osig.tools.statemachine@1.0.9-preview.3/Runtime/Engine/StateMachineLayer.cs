// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public class StateMachineLayer {

    public string Name => _definition.Name;

    [SerializeField]
    private StateMachineLayerDefinition _definition;
    public StateMachineLayerDefinition Definition {
      get => _definition;
    }

    public InterpolationSettings DefaultTransition {
      get => _definition.DefaultTransition;
      set { _definition.DefaultTransition = value; }
    }

    [SerializeField]
    internal StateWithAge CurrentStateWithCount;
    public string CurrentState {
      get => CurrentStateWithCount.Name;
    }

    [SerializeField]
    private List<Transition> _currentTransitions = new List<Transition>();
    public IReadOnlyList<Transition> CurrentTransitions => _currentTransitions;

    internal void ClearTransitions() {
      _currentTransitions.Clear();
    }

    internal void AddTransition(Transition transition) {
      _currentTransitions.Add(transition);
    }

    internal void UpdateTransitions() {
      //First update transition progress
      int youngestCompleteTransition = -1;

      for (int i = 0; i < _currentTransitions.Count; i++) {
        var transition = _currentTransitions[i];

        float transitionTime = Time.time - transition.StartTime;
        if (transitionTime >= transition.Settings.Duration) {
          transition.Progress = 1.0f;
          youngestCompleteTransition = i;
          CurrentStateWithCount.Name = transition.ToState;
          CurrentStateWithCount.Age = transition.ToStateAge;
        } else {
          transition.Progress = transition.Settings.Interpolate(Time.time - transition.StartTime);
        }

        _currentTransitions[i] = transition;
      }

      //Remove transitions that have been completed
      if (youngestCompleteTransition != -1) {
        _currentTransitions.RemoveRange(0, youngestCompleteTransition + 1);
      }
    }

    public StateMachineLayer(StateMachine machine, StateMachineLayerDefinition definition) {
      _definition = definition;
      CurrentStateWithCount = machine.StatePath[machine.StatePath.Count - 1];
    }

    public StateMachineLayer(StateMachineLayer reference) {
      _definition = reference._definition;
      CurrentStateWithCount = reference.CurrentStateWithCount;
    }
  }
}

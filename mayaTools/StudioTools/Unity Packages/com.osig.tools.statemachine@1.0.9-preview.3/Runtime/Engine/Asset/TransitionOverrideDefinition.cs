// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct TransitionOverrideDefinition {

    public StatesRef FromState;
    public StatesRef ToState;
    public InterpolationSettings Settings;

    public bool DoesMatch(StateRef fromState, StateRef toState) {
      return FromState.ContainsStateRef(fromState) && ToState.ContainsStateRef(toState);
    }
  }
}

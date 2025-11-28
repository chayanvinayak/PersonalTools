// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct StateMachineLayerDefinition {

    public string Name;
    public int Id;

    public InterpolationSettings DefaultTransition;
    public List<TransitionOverrideDefinition> TransitionOverrides;

    public InterpolationSettings GetInterpolationSettingsForTransition(StateRef fromState, StateRef toState) {
      foreach (var transitionOverride in TransitionOverrides) {
        if (transitionOverride.DoesMatch(fromState, toState)) {
          return transitionOverride.Settings;
        }
      }
      return DefaultTransition;
    }
  }
}

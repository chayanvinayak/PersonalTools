// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;

namespace OSIG.Tools.StateMachines {

  [AttributeUsage(AttributeTargets.Field, AllowMultiple = false)]
  public class RequireStates : StateMachineRequirementAttribute {

    public readonly string[] States;

    public RequireStates(params string[] states) {
      States = states;
    }

#if UNITY_EDITOR
    public override bool IsSatisfied(StateMachineDefinition definition, out string message) {
      var missingStates = States.Except(definition.States.Select(s => StateUtils.GetLeafStateName(s.Name))).ToList();

      switch (missingStates.Count) {
        case 0:
          message = null;
          return true;
        case 1:
          message = $"Requires the state {missingStates.First()}.";
          return false;
        default:
          message = $"Requires the states {string.Join(", ", missingStates.Take(missingStates.Count - 1))}, and {missingStates.Last()}.";
          return false;
      }
    }

    public override void OnCreateSatisfactoryMachine(StateMachineDefinition definition) {
      foreach (var state in States) {
        if (!definition.States.Any(s => s.Name == state)) {
          definition.AddState(state);
        }
      }
    }
#endif
  }
}

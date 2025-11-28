// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [AddComponentMenu("Debug/Transition Logger", order: 1001)]
  public class DebugTransitionLogger : StateMachineDefinitionComponent {

    public bool Enabled = true;

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      machine.AddComponent(new TransitionLoggerComponent() {
        Def = this
      });
    }

    private class TransitionLoggerComponent : IStateMachineComponent {

      public DebugTransitionLogger Def;

      public void OnAttachedToMachine(StateMachine machine) {
        machine.OnAnyTransitionEvent += OnAnyTransition;
      }

      public void OnMachineUpdated(StateMachine machine) { }

      public void OnRemovedFromMachine(StateMachine machine) {
        machine.OnAnyTransitionEvent -= OnAnyTransition;
      }

      private void OnAnyTransition(StateMachine.StateChangeEventArgs args) {
        if (Def.Enabled) {
          Debug.Log(args.State + " : " + args.Type);
        }
      }
    }
  }
}

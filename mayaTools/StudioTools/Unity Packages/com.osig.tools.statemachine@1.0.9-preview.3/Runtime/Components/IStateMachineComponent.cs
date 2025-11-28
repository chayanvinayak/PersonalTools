// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.StateMachines {

  public interface IStateMachineComponent {

    void OnAttachedToMachine(StateMachine machine);
    void OnRemovedFromMachine(StateMachine machine);

    void OnMachineUpdated(StateMachine machine);
  }
}

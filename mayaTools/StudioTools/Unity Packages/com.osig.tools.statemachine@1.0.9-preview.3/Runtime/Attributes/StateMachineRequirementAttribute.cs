// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;

namespace OSIG.Tools.StateMachines {

  public abstract class StateMachineRequirementAttribute : Attribute {

#if UNITY_EDITOR
    public abstract bool IsSatisfied(StateMachineDefinition definition, out string message);
    public abstract void OnCreateSatisfactoryMachine(StateMachineDefinition definition);
#endif

  }
}

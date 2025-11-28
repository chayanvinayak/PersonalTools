// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;

namespace OSIG.Tools.StateMachines {

  public interface IWillCreateVariable {
    string VariableName { get; set; }
    Type VariableType { get; }
  }
}

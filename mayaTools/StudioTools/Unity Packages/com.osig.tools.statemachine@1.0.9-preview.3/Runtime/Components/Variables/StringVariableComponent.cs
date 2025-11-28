// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/String")]
  public class StringVariableComponent : BasicVariableComponent<string> {

    protected override VariableBase<string> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<string, JumpInterpolator<string>>(args.KeyframeName, args.LayerName);
    }
  }
}

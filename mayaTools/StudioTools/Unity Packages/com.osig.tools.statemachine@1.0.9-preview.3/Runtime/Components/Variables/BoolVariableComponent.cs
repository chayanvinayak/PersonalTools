// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Bool")]
  public class BoolVariableComponent : BasicVariableComponent<bool> {

    protected override VariableBase<bool> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<bool, BoolInterpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

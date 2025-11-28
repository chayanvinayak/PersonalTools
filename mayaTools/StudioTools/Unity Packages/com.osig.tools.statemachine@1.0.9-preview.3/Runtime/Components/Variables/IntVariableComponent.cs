// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Int")]
  public class IntVariableComponent : BasicVariableComponent<int> {

    protected override VariableBase<int> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<int, IntInterpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

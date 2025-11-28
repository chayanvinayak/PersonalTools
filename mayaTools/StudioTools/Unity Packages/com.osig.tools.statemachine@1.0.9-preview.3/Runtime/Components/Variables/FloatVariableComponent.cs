// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Float")]
  public class FloatVariableComponent : BasicVariableComponent<float> {

    protected override VariableBase<float> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<float, FloatInterpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

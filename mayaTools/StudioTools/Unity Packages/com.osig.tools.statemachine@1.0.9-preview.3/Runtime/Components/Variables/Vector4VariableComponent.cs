// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Vector4")]
  public class Vector4VariableComponent : BasicVariableComponent<Vector4> {

    protected override VariableBase<Vector4> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Vector4, Vector4Interpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

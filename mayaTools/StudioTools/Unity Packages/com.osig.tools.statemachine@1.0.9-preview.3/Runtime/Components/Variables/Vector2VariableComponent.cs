// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Vector2")]
  public class Vector2VariableComponent : BasicVariableComponent<Vector2> {

    protected override VariableBase<Vector2> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Vector2, Vector2Interpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

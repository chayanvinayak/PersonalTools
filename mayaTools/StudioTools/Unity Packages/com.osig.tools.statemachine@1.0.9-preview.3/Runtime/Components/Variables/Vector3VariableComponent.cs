// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Vector3")]
  public class Vector3VariableComponent : BasicVariableComponent<Vector3> {

    protected override VariableBase<Vector3> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Vector3, Vector3Interpolator>(args.KeyframeName, args.LayerName);
    }
  }
}

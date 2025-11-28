// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Material", order: 101)]
  public class MaterialVariableComponent : BasicVariableComponent<Material> {

    protected override VariableBase<Material> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Material, JumpInterpolator<Material>>(args.KeyframeName, args.LayerName);
    }
  }
}

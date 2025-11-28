// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Sprite", order: 101)]
  public class SpriteVariableComponent : BasicVariableComponent<Sprite> {

    protected override VariableBase<Sprite> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Sprite, JumpInterpolator<Sprite>>(args.KeyframeName, args.LayerName);
    }
  }
}
